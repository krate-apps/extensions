#!/usr/bin/env bash
# Vendor official Krate client themes into this repository.
# Theme.Park packs live next to those files under {app}/themes/themepark-*;
# this sync must never delete them, nor the App Store meta.yaml files.
#
#   KRATE_THEME_ROOT=/path/to/krate-theme bash .github/scripts/sync-krate-theme.sh
set -euo pipefail

theme_root="${KRATE_THEME_ROOT:-}"
ext_root="$(cd "$(dirname "$0")/../.." && pwd)"

if [[ -z "${theme_root}" || ! -d "${theme_root}" ]]; then
	echo "usage: KRATE_THEME_ROOT=<krate-theme checkout> $0" >&2
	exit 2
fi

theme_root="$(cd "${theme_root}" && pwd)"

theme_dest() {
	local app="$1"
	if [[ "${app}" == "rutorrent" ]]; then
		printf '%s\n' "${ext_root}/rutorrent/themes/Krate/"
	else
		printf '%s\n' "${ext_root}/${app}/themes/"
	fi
}

rsync_theme() {
	local app="$1" src dest
	src="${theme_root}/${app}/"
	dest="$(theme_dest "${app}")"
	mkdir -p "${dest}"
	rsync -a --delete \
		--exclude '.git/' \
		--exclude '.github/' \
		--exclude 'tests/' \
		--exclude 'scripts/' \
		--exclude 'docs/' \
		--exclude 'package.json' \
		--exclude '.gitattributes' \
		--exclude '.gitkeep' \
		--exclude 'themepark-*/' \
		--exclude 'meta.yaml' \
		"${src}" "${dest}"
	printf '%s\n' 'KRATE-maintained; synced from krate-apps/krate-theme.' >"${dest}/.krate"
	echo "synced ${app} -> ${dest#"${ext_root}"/}"
}

changed=0
for d in "${theme_root}"/*/; do
	app="$(basename "${d}")"
	[[ -f "${theme_root}/${app}/plugin.info" ]] || continue
	# Transmission WebUI ships in the application package; keep Theme.Park packs.
	if [[ "${app}" == "transmission" ]]; then
		echo "skipping transmission Krate overlay"
		continue
	fi
	rsync_theme "${app}"
	changed=1
done

if [[ "${changed}" -eq 1 ]]; then
	echo "sync-krate-theme: done"
else
	echo "sync-krate-theme: nothing synced"
fi
