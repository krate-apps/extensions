#!/usr/bin/env python3
"""
Build EXTENSIONS_CATALOG.json from nested meta.yaml files in krate-apps/extensions.

Contract: ai/docs/ecommerce/schemas/extensions-catalog.schema.json
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import yaml

LINK_FALLBACK = "https://runkrate.com/docs/"
SKIP_PARTS = {".git", ".github"}
SCHEMA = Path(__file__).resolve().parent / "extensions-catalog.schema.json"


def load_yaml(path: Path) -> dict:
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    return data if isinstance(data, dict) else {}


def normalize_links(raw: dict) -> dict:
    hp = raw.get("homepage") or raw.get("documentation") or raw.get("source") or LINK_FALLBACK
    doc = raw.get("documentation") or hp
    src = raw.get("source") or hp
    out: dict = {"homepage": str(hp), "documentation": str(doc), "source": str(src)}
    med = raw.get("krate_docs")
    if med:
        out["krate_docs"] = str(med)
    return out


def github_url(repo: str) -> str:
    repo = repo.strip().removeprefix("https://github.com/").removesuffix(".git")
    return f"https://github.com/{repo}"


def load_provenance(root: Path) -> dict[str, str]:
    mapping = {
        "rutorrent/ext/diskspace": "Novik/ruTorrent",
        "rutorrent/themes/Krate": "krate-apps/krate-torrent",
        "qbittorrent/themes": "krate-apps/krate-theme",
        "flood/themes": "krate-apps/krate-theme",
        "deluge/themes": "krate-apps/krate-theme",
        "transmission/themes": "krate-apps/krate-theme",
    }
    sources_path = root / "rutorrent" / "sources.yaml"
    if sources_path.is_file():
        sources = load_yaml(sources_path)
        for row in sources.get("plugins") or []:
            if isinstance(row, dict) and row.get("target") and row.get("repo"):
                mapping[f"rutorrent/ext/{row['target']}"] = str(row["repo"])
        for row in sources.get("themes") or []:
            if isinstance(row, dict) and row.get("target") and row.get("repo"):
                mapping[f"rutorrent/themes/{row['target']}"] = str(row["repo"])
    themepark_path = root / "themepark" / "sources.yaml"
    if themepark_path.is_file():
        themepark = load_yaml(themepark_path)
        repo = str(themepark.get("repo") or "themepark-dev/theme.park")
        for app in themepark.get("apps") or []:
            if not isinstance(app, dict) or not app.get("id"):
                continue
            for palette in themepark.get("palettes") or []:
                if isinstance(palette, dict) and palette.get("id"):
                    mapping[f"{app['id']}/themes/themepark-{palette['id']}"] = repo
    return mapping


def discover(root: Path) -> list[Path]:
    if not root.is_dir():
        return []
    found: list[Path] = []
    for meta in sorted(root.rglob("meta.yaml")):
        if any(part in SKIP_PARTS for part in meta.parts):
            continue
        found.append(meta.parent)
    return found


def build_addon(pack_dir: Path, root: Path, provenance: dict[str, str] | None = None) -> dict:
    meta = load_yaml(pack_dir / "meta.yaml")
    app_id = str(meta.get("id") or pack_dir.name)
    name = str(meta.get("name") or app_id)
    category = str(meta.get("category") or "").strip().lower()
    kind = str(meta.get("kind") or "").strip().lower()
    if category not in ("extensions", "themes"):
        category = "themes" if kind == "theme" else "extensions"
    if kind not in ("ext", "theme"):
        kind = "theme" if category == "themes" else "ext"
    app = str(meta.get("app") or meta.get("require") or "").strip()
    require = str(meta.get("require") or app).strip()
    pack_path = str(meta.get("pack_path") or pack_dir.relative_to(root).as_posix()).strip()
    tier = str(meta.get("tier") or "free")
    if tier not in ("free", "pro"):
        tier = "free"
    install_mode = str(meta.get("install_mode") or "local")
    if install_mode not in ("local", "remote"):
        install_mode = "local"
    desc = str(meta.get("description") or f"{name} add-on.")
    parent_logo = f"/applications/core/{app}/{app}.png" if app else ""
    logo = str(meta.get("logo") or parent_logo or f"/applications/community/{app_id}.png")
    links = normalize_links(meta.get("links") if isinstance(meta.get("links"), dict) else {})
    repo = (provenance or {}).get(pack_path)
    if repo:
        url = github_url(repo)
        links["homepage"] = url
        links["source"] = url
    admin_only = bool(meta.get("admin_only")) if "admin_only" in meta else (kind == "ext" and app == "rutorrent")
    return {
        "id": app_id,
        "name": name,
        "type": "community",
        "category": category,
        "tier": tier,
        "install_mode": install_mode,
        "options": [],
        "description": desc,
        "logo": logo,
        "links": links,
        "pack_path": pack_path,
        "kind": kind,
        "app": app,
        "require": require,
        "admin_only": admin_only,
    }


def validate(doc: dict) -> None:
    try:
        import jsonschema
    except ImportError:
        print("warning: jsonschema not installed; skip schema validation", file=sys.stderr)
        return
    if not SCHEMA.is_file():
        print(f"warning: schema not found: {SCHEMA}", file=sys.stderr)
        return
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    jsonschema.validate(instance=doc, schema=schema)


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate EXTENSIONS_CATALOG.json from pack meta.yaml files.")
    parser.add_argument("--extensions-dir", type=Path, required=True, help="Root of krate-apps/extensions")
    parser.add_argument("--output", type=Path, required=True, help="Destination JSON path")
    parser.add_argument("--no-validate", action="store_true", help="Skip JSON Schema validation")
    args = parser.parse_args()

    root = args.extensions_dir.resolve()
    provenance = load_provenance(root)
    apps = [build_addon(pack_dir, root, provenance) for pack_dir in discover(root)]
    apps.sort(key=lambda item: item["id"])
    doc = {
        "generated_at": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "schema_version": 1,
        "apps": apps,
        "signature": "UNSIGNED-GENERATED-CATALOG-REGENERATE-IN-RELEASE-PIPELINE",
    }
    if not args.no_validate:
        validate(doc)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Wrote {args.output} ({len(apps)} addons)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
