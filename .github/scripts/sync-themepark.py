#!/usr/bin/env python3
"""Vendor Theme.Park CSS packs for KRATE-supported apps.

Each official palette becomes one self-contained folder:
  <app>/themes/themepark-<palette>/

Install downloads that folder only. CSS /css and /resources URLs are rewritten
to pack-relative paths so the files can be served locally.
"""
from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
SOURCES = ROOT / "themepark" / "sources.yaml"
URL_RE = re.compile(
    r"""url\(\s*(['"]?)(/(?:css|resources)/[^'")]+)\1\s*\)""",
    re.IGNORECASE,
)
IMPORT_RE = re.compile(
    r"""@import\s+(?:url\(\s*)?(['"]?)(/(?:css|resources)/[^'")\s]+)\1\s*\)?""",
    re.IGNORECASE,
)
COMMENT_RE = re.compile(r"/\*.*?\*/", re.DOTALL)


def load_sources() -> dict:
    data = yaml.safe_load(SOURCES.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise SystemExit(f"invalid sources file: {SOURCES}")
    return data


def clone_upstream(repo: str, branch: str, dest: Path) -> None:
    url = repo if repo.startswith("http") else f"https://github.com/{repo}.git"
    subprocess.run(
        ["git", "clone", "--depth", "1", "--branch", branch, url, str(dest)],
        check=True,
    )


def strip_comments(text: str) -> str:
    return COMMENT_RE.sub("", text)


def collect_refs(text: str) -> set[str]:
    refs: set[str] = set()
    cleaned = strip_comments(text)
    for match in URL_RE.finditer(cleaned):
        refs.add(match.group(2))
    for match in IMPORT_RE.finditer(cleaned):
        refs.add(match.group(2))
    return refs


def rel_url(from_file: Path, pack_root: Path, absolute: str) -> str:
    target = pack_root / absolute.lstrip("/")
    return Path(os.path.relpath(target, from_file.parent)).as_posix()


def rewrite_css(path: Path, pack_root: Path) -> None:
    text = path.read_text(encoding="utf-8")

    def repl_url(match: re.Match[str]) -> str:
        quote, absolute = match.group(1), match.group(2)
        return f"url({quote}{rel_url(path, pack_root, absolute)}{quote})"

    def repl_import(match: re.Match[str]) -> str:
        quote, absolute = match.group(1), match.group(2)
        q = quote or '"'
        return f"@import url({q}{rel_url(path, pack_root, absolute)}{q})"

    text = URL_RE.sub(repl_url, text)
    text = IMPORT_RE.sub(repl_import, text)
    path.write_text(text, encoding="utf-8")


def copy_file(src: Path, dest: Path) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dest)


def resolve_upstream(upstream: Path, absolute: str) -> Path:
    return upstream / absolute.lstrip("/")


def gather_tree(upstream: Path, seeds: list[Path]) -> tuple[set[Path], set[Path]]:
    files: set[Path] = set()
    resources: set[Path] = set()
    queue = list(seeds)
    seen: set[Path] = set()
    while queue:
        current = queue.pop()
        if current in seen or not current.is_file():
            continue
        seen.add(current)
        files.add(current)
        if current.suffix.lower() != ".css":
            continue
        for ref in collect_refs(current.read_text(encoding="utf-8", errors="replace")):
            target = resolve_upstream(upstream, ref)
            if not target.exists():
                print(f"warning: missing upstream asset {ref}", file=sys.stderr)
                continue
            if target.is_dir():
                for child in target.rglob("*"):
                    if child.is_file():
                        resources.add(child)
                        if child.suffix.lower() == ".css":
                            queue.append(child)
            else:
                if "/resources/" in ref or ref.startswith("/resources/"):
                    resources.add(target)
                queue.append(target)
    return files, resources


def base_css_files(upstream: Path, css_app: str) -> list[Path]:
    folder = upstream / "css" / "base" / css_app
    if not folder.is_dir():
        raise SystemExit(f"missing Theme.Park base CSS for {css_app}")
    files = sorted(folder.glob("*-base.css"))
    if not files:
        raise SystemExit(f"no *-base.css in {folder}")
    return files


def write_entry(pack: Path, palette: str, css_app: str, base_name: str, dest_name: str) -> None:
    body = (
        f"/* Theme.Park {palette} for {css_app}. Activation is a separate step. */\n"
        f'@import url("css/theme-options/{palette}.css");\n'
        f'@import url("css/base/{css_app}/{base_name}");\n'
    )
    (pack / dest_name).write_text(body, encoding="utf-8")


def write_meta(pack: Path, app: dict, palette: dict, sources: dict) -> None:
    app_id = str(app["id"])
    palette_id = str(palette["id"])
    pack_path = f"{app_id}/themes/themepark-{palette_id}"
    homepage = str(sources.get("homepage") or "https://theme-park.dev")
    docs = str(sources.get("documentation") or homepage)
    source = f"https://github.com/{sources['repo']}"
    meta = {
        "id": f"theme-{app_id}-themepark-{palette_id}",
        "name": f"Theme.Park {palette['name']}",
        "description": f"Theme.Park {palette['name']} theme for {app['name']}.",
        "category": "themes",
        "kind": "theme",
        "app": app_id,
        "pack_path": pack_path,
        "admin_only": False,
        "require": app_id,
        "tier": "free",
        "install_mode": "local",
        "logo": str(app["logo"]),
        "links": {
            "homepage": homepage,
            "documentation": docs,
            "source": source,
        },
    }
    (pack / "meta.yaml").write_text(yaml.safe_dump(meta, sort_keys=False), encoding="utf-8")


def vendor_pack(upstream: Path, sources: dict, app: dict, palette: dict) -> Path:
    app_id = str(app["id"])
    css_app = str(app["css"])
    palette_id = str(palette["id"])
    pack = ROOT / app_id / "themes" / f"themepark-{palette_id}"
    if pack.exists():
        shutil.rmtree(pack)
    pack.mkdir(parents=True)

    palette_css = upstream / "css" / "theme-options" / f"{palette_id}.css"
    if not palette_css.is_file():
        raise SystemExit(f"missing palette CSS {palette_css}")

    seeds = [palette_css, *base_css_files(upstream, css_app)]
    css_files, resources = gather_tree(upstream, seeds)

    for src in sorted(css_files):
        rel = src.relative_to(upstream)
        copy_file(src, pack / rel)
    for src in sorted(resources):
        rel = src.relative_to(upstream)
        copy_file(src, pack / rel)

    license_src = upstream / "LICENSE"
    copy_file(license_src, pack / "LICENSE")

    bases = base_css_files(upstream, css_app)
    primary = next((p for p in bases if p.name == f"{css_app}-base.css"), bases[0])
    write_entry(pack, palette_id, css_app, primary.name, "theme.css")
    for extra in bases:
        if extra.name == primary.name:
            continue
        suffix = extra.name.removeprefix(f"{css_app}-").removesuffix("-base.css")
        write_entry(pack, palette_id, css_app, extra.name, f"theme-{suffix}.css")

    for css in pack.rglob("*.css"):
        rewrite_css(css, pack)

    write_meta(pack, app, palette, sources)
    return pack


def clean_stale(expected: set[Path]) -> None:
    for meta in ROOT.glob("*/themes/themepark-*/meta.yaml"):
        pack = meta.parent
        if pack not in expected:
            shutil.rmtree(pack)


def main() -> int:
    parser = argparse.ArgumentParser(description="Vendor Theme.Park packs for KRATE apps.")
    parser.add_argument("--upstream", type=Path, help="Existing Theme.Park checkout")
    args = parser.parse_args()

    sources = load_sources()
    tmp: tempfile.TemporaryDirectory[str] | None = None
    if args.upstream:
        upstream = args.upstream.resolve()
    else:
        tmp = tempfile.TemporaryDirectory(prefix="themepark-")
        upstream = Path(tmp.name) / "src"
        clone_upstream(str(sources["repo"]), str(sources.get("branch") or "master"), upstream)

    expected: set[Path] = set()
    try:
        for app in sources.get("apps") or []:
            for palette in sources.get("palettes") or []:
                expected.add(vendor_pack(upstream, sources, app, palette))
        clean_stale(expected)
    finally:
        if tmp is not None:
            tmp.cleanup()

    print(f"Wrote {len(expected)} Theme.Park packs")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
