#!/usr/bin/env bash
# GitHub Actions only — clone sources.yaml into rutorrent/ext/ and rutorrent/themes/.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/../.." && pwd)/rutorrent"
YAML="${ROOT}/sources.yaml"
declare -A REPO_CACHE=()

save_pack_meta() {
	local dest="$1" stash="$2"
	if [[ -f "${dest}/meta.yaml" ]]; then
		cp -a "${dest}/meta.yaml" "${stash}"
	else
		rm -f "${stash}"
	fi
}

restore_pack_meta() {
	local dest="$1" stash="$2"
	if [[ -f "${stash}" && -d "${dest}" ]]; then
		cp -a "${stash}" "${dest}/meta.yaml"
	fi
	rm -f "${stash}"
}

git_clone() {
	local repo="$1" dest="$2" url clone_url branch token meta_stash
	if [[ "${repo}" == http://* || "${repo}" == https://* || "${repo}" == git@* ]]; then
		url="${repo}"
	else
		url="https://github.com/${repo}"
	fi
	clone_url="${url}"
	token="${GH_TOKEN:-${GITHUB_TOKEN:-}}"
	# Private same-org repos need a token with access beyond the default
	# GITHUB_TOKEN (repo-scoped). Prefer a PAT/app token exported as GH_TOKEN.
	if [[ -n "${token}" && "${url}" == https://github.com/* ]]; then
		clone_url="https://x-access-token:${token}@${url#https://}"
	fi
	branch="$(git ls-remote --symref "${clone_url}" HEAD 2>/dev/null |
		awk '/^ref:/ { sub(/refs\/heads\//, "", $2); print $2; exit }')"
	branch="${branch:-main}"
	meta_stash="$(mktemp)"
	save_pack_meta "${dest}" "${meta_stash}"
	rm -rf "${dest}"
	if ! git clone --depth 1 --branch "${branch}" "${clone_url}" "${dest}"; then
		echo "sync-rutorrent-sources: git clone failed for ${repo} (branch=${branch})" >&2
		echo "sync-rutorrent-sources: private sources need a .krate skip marker or a token that can read them" >&2
		restore_pack_meta "${dest}" "${meta_stash}"
		exit 128
	fi
	# Nested .git would make the parent repo record gitlinks (submodules) on commit.
	rm -rf "${dest}/.git"
	restore_pack_meta "${dest}" "${meta_stash}"
}

repo_checkout_dir() {
	local repo="$1"
	if [[ -z "${REPO_CACHE[${repo}]:-}" ]]; then
		REPO_CACHE["${repo}"]="$(mktemp -d)"
		git_clone "${repo}" "${REPO_CACHE[${repo}]}"
	fi
	printf '%s' "${REPO_CACHE[${repo}]}"
}

install_theme() {
	local repo="$1" target="$2" path="$3" dest src meta_stash
	dest="${ROOT}/themes/${target}"
	[[ -f "${dest}/.krate" ]] && return 0
	if [[ -z "${path}" || "${path}" == "." ]]; then
		git_clone "${repo}" "${dest}"
		return 0
	fi
	src="$(repo_checkout_dir "${repo}")/${path}"
	[[ -d "${src}" ]] || {
		echo "sync-rutorrent-sources: missing ${path} in ${repo}" >&2
		exit 1
	}
	meta_stash="$(mktemp)"
	save_pack_meta "${dest}" "${meta_stash}"
	rm -rf "${dest}"
	cp -a "${src}" "${dest}"
	rm -rf "${dest}/.git"
	restore_pack_meta "${dest}" "${meta_stash}"
}

cleanup() {
	local d
	for d in "${REPO_CACHE[@]}"; do
		rm -rf "${d}"
	done
}
trap cleanup EXIT

[[ -f "${YAML}" ]] || exit 0

while IFS=$'\t' read -r kind repo target path; do
	[[ -n "${repo}" && -n "${target}" ]] || continue
	if [[ "${kind}" == plugins ]]; then
		dest="${ROOT}/ext/${target}"
		[[ -f "${dest}/.krate" ]] && continue
		git_clone "${repo}" "${dest}"
	elif [[ "${kind}" == themes ]]; then
		install_theme "${repo}" "${target}" "${path}"
	fi
done < <(awk '
	function trim(s) { sub(/^ +| +$/, "", s); return s }
	function flush() {
		if (k != "" && r != "" && t != "") print k "\t" r "\t" t "\t" p
	}
	/^plugins:/ { flush(); k = "plugins"; r = ""; t = ""; p = "."; next }
	/^themes:/ { flush(); k = "themes"; r = ""; t = ""; p = "."; next }
	/^[[:space:]]*- repo:/ {
		flush()
		sub(/^[^:]*:[[:space:]]*/, ""); r = trim($0); t = ""; p = "."
		next
	}
	/^[[:space:]]*target:/ { sub(/^[^:]*:[[:space:]]*/, ""); t = trim($0); next }
	/^[[:space:]]*path:/ { sub(/^[^:]*:[[:space:]]*/, ""); p = trim($0); next }
	END { flush() }
' "${YAML}")

echo "sync-rutorrent-sources: done"
