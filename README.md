<!-- KRATE-README-HEADER:START -->
<p align="center">
  <a href="https://github.com/runkrate">
    <img src="https://raw.githubusercontent.com/runkrate/.github/main/assets/logo/logo.png" alt="KRATE" width="128" />
  </a>
</p>

<p align="center">
  <a href="https://github.com/runkrate/krate/stargazers"><img src="https://img.shields.io/github/stars/runkrate/krate?style=flat-square&logo=github" alt="GitHub stars" /></a>
  <a href="https://github.com/runkrate/krate/releases"><img src="https://img.shields.io/github/v/release/runkrate/krate?style=flat-square&label=version" alt="Current version" /></a>
  <a href="https://github.com/runkrate/krate/blob/main/LICENSE"><img src="https://img.shields.io/github/license/runkrate/krate?style=flat-square" alt="License" /></a>
</p>

<p align="center">
  <a href="https://runkrate.com"><img src="https://img.shields.io/badge/Website-runkrate.com-0A66C2?style=flat-square" alt="Website" /></a>
  <a href="https://runkrate.com/docs"><img src="https://img.shields.io/badge/Docs-runkrate.com%2Fdocs-111827?style=flat-square" alt="Docs" /></a>
  <a href="https://github.com/runkrate/hub/issues"><img src="https://img.shields.io/github/issues-search/runkrate/hub?query=is%3Aopen&style=flat-square&label=issues%2FPRs" alt="Open issues and pull requests" /></a>
</p>
<!-- KRATE-README-HEADER:END -->

# Extensions

Optional **third-party plugins and themes** packaged for KRATE applications. Each item ships a `meta.yaml` so the App Store can list it under **extensions** or **themes**.

KRATE syncs upstream trees (see [`rutorrent/sources.yaml`](rutorrent/sources.yaml) and [`themepark/sources.yaml`](themepark/sources.yaml)) and applies packaging metadata. Hosts download **one folder** per install (`zen extensions add <user> <id>`) from the `main` branch. The App Store listing comes from the signed `EXTENSIONS_CATALOG.json` asset on `extensions-*` GitHub releases. This material is **not** part of the core `krate` `.deb`.

**This project has no affiliation with the upstream maintainers of these plugins or themes.** We only redistribute and package them for convenience on KRATE. Each extension keeps **its own upstream license** — there is no single license for the vendored trees. Packaging scripts and KRATE metadata in this repo are under [AGPL-3.0](LICENSE); see also [`rutorrent/THIRD_PARTY_NOTICES.md`](rutorrent/THIRD_PARTY_NOTICES.md).

## Install KRATE

Do **not** clone this repository to install KRATE. Usable releases come only from [`runkrate/krate`](https://github.com/runkrate/krate).

Follow the install instructions in the [`runkrate/krate` README](https://github.com/runkrate/krate#install). Install the target app first (e.g. ruTorrent), then add an extension or theme from the App Store, or with:

```bash
zen extensions add <user> ext-rutorrent-filemanager
zen extensions add <user> theme-qbittorrent-krate
```

Install copies the folder into place. Activation is a separate step.

ruTorrent **plugins** (`ext-rutorrent-*`) are admin-only. Themes are available to the user who has the matching client.

## What this repository contains

| Path                     | Contents                              |
| ------------------------ | ------------------------------------- |
| `rutorrent/ext/`         | Vendored ruTorrent plugins            |
| `rutorrent/themes/`      | Vendored ruTorrent themes             |
| `qbittorrent/themes/`    | Krate theme for qBittorrent           |
| `flood/themes/`          | Krate theme for Flood                 |
| `deluge/themes/`         | Krate theme for Deluge                |
| `transmission/themes/`   | Krate theme for Transmission          |
| `<app>/themes/themepark-*` | Theme.Park palettes for KRATE apps  |
| `rutorrent/sources.yaml` | Upstream GitHub sources used for sync |
| `themepark/sources.yaml` | Theme.Park apps and official palettes |
| `.github/`               | Upstream sync workflow and catalog releases |

Each installable folder contains `meta.yaml` (`id`, `category`, `pack_path`, `require`, `admin_only`).

## Listed extensions (upstream)

Links point to the **official upstream repository** for each add-on (not to this packaging repo).

### Plugins (`rutorrent/ext/`)

| Extension               | Upstream                                                                                                            |
| ----------------------- | ------------------------------------------------------------------------------------------------------------------- |
| `all-seeders`           | [AkdM/rutorrent-all-seeders](https://github.com/AkdM/rutorrent-all-seeders)                                         |
| `autodl-irssi`          | [autodl-community/autodl-rutorrent](https://github.com/autodl-community/autodl-rutorrent)                           |
| `discord`               | [DoAndroids/rutorrent-discord](https://github.com/DoAndroids/rutorrent-discord)                                     |
| `diskspace`             | [Novik/ruTorrent (PluginDiskspace)](https://github.com/Novik/ruTorrent/wiki/PluginDiskspace)                        |
| `filemanager`           | [nelu/rutorrent-filemanager](https://github.com/nelu/rutorrent-filemanager)                                         |
| `filemanager-media`     | [nelu/rutorrent-filemanager-media](https://github.com/nelu/rutorrent-filemanager-media)                             |
| `filemanager-share`     | [nelu/rutorrent-filemanager-share](https://github.com/nelu/rutorrent-filemanager-share)                             |
| `hide-dotpaths`         | [QuickBox/rutorrent_hide-dotpaths](https://github.com/QuickBox/rutorrent_hide-dotpaths)                             |
| `logoff`                | [QuickBox/rutorrent_logoff](https://github.com/QuickBox/rutorrent_logoff)                                           |
| `pausewebui`            | [Ardakilic/rutorrent-pausewebui](https://github.com/Ardakilic/rutorrent-pausewebui)                                 |
| `plimits`               | [Micdu70/rutorrent-plimits](https://github.com/Micdu70/rutorrent-plimits)                                           |
| `qb-filemanager`        | [QuickBox/rutorrent_filemanager](https://github.com/QuickBox/rutorrent_filemanager)                                 |
| `ratiocolor`            | [Azema/rutorrent-ratiocolor](https://github.com/Azema/rutorrent-ratiocolor)                                         |
| `rename-torrent`        | [Fleshgrinder/rutorrent-rename](https://github.com/Fleshgrinder/rutorrent-rename)                                   |
| `toggle-details-button` | [Micdu70/plugin-toggle_details_button-ruTorrent](https://github.com/Micdu70/plugin-toggle_details_button-ruTorrent) |
| `trackerstatus`         | [Micdu70/rutorrent-trackerstatus](https://github.com/Micdu70/rutorrent-trackerstatus)                               |
| `trklimit`              | [Pingblue/trklimit](https://github.com/Pingblue/trklimit)                                                           |
| `mobile`                | [krate-apps/ruTorrent-Mobile](https://github.com/krate-apps/ruTorrent-Mobile) (replaces bundled Novik `mobile`)     |

### Themes (`rutorrent/themes/`)

| Theme             | Upstream                                                                                                |
| ----------------- | ------------------------------------------------------------------------------------------------------- |
| `Agent34`         | [artyuum/3rd-party-rutorrent-themes](https://github.com/artyuum/3rd-party-rutorrent-themes)             |
| `Agent46`         | [artyuum/3rd-party-rutorrent-themes](https://github.com/artyuum/3rd-party-rutorrent-themes)             |
| `DarkBetter`      | [chocolatkey/DarkBetter](https://github.com/chocolatkey/DarkBetter)                                     |
| `Dracula`         | [karrni/ruTorrent-Dracula](https://github.com/karrni/ruTorrent-Dracula)                                 |
| `FlatUI_Dark`     | [artyuum/3rd-party-rutorrent-themes](https://github.com/artyuum/3rd-party-rutorrent-themes)             |
| `FlatUI_Light`    | [artyuum/3rd-party-rutorrent-themes](https://github.com/artyuum/3rd-party-rutorrent-themes)             |
| `FlatUI_Material` | [artyuum/3rd-party-rutorrent-themes](https://github.com/artyuum/3rd-party-rutorrent-themes)             |
| `Krate`           | [krate-apps/krate-torrent](https://github.com/krate-apps/krate-torrent)                                 |
| `MaterialDesign`  | [themightykitten/ruTorrent-MaterialDesign](https://github.com/themightykitten/ruTorrent-MaterialDesign) |
| `OblivionBlue`    | [InAnimaTe/rutorrent-themes](https://github.com/InAnimaTe/rutorrent-themes)                             |
| `rtModern-Remix`  | [Teal-c/rtModern-Remix](https://github.com/Teal-c/rtModern-Remix)                                       |

### Theme.Park (`<app>/themes/themepark-*`)

Official [Theme.Park](https://github.com/themepark-dev/theme.park) palettes are packaged for every KRATE catalog app that Theme.Park supports. Each palette is a separate folder (`theme-<app>-themepark-<palette>`). CSS paths are rewritten so the pack can be served locally. Install copies the folder; activation stays a separate step.

## Automatic updates

Every Monday at 06:00 UTC, and whenever the source lists or sync scripts change, `.github/workflows/upstream-sync.yml`:

1. Refreshes ruTorrent plugins and themes from [`rutorrent/sources.yaml`](rutorrent/sources.yaml)
2. Refreshes official Theme.Park palettes from [`themepark/sources.yaml`](themepark/sources.yaml)
3. Refreshes Krate client themes from [`krate-apps/krate-theme`](https://github.com/krate-apps/krate-theme)
4. Commits the result on `develop`, then opens or merges the `develop` → `main` pull request

A push to `main` publishes the signed `EXTENSIONS_CATALOG.json` release. Krate client themes are also synced after a successful `krate-theme` CI run.

Regenerate Theme.Park packs by hand with:

```bash
python3 .github/scripts/sync-themepark.py
```

## Useful links

- [Documentation](https://runkrate.com/docs)
- [Report a bug or suggest a feature](https://github.com/runkrate/hub/issues)

## Contributing

Want to add or update an extension pack? Prefer updating [`rutorrent/sources.yaml`](rutorrent/sources.yaml) or [`themepark/sources.yaml`](themepark/sources.yaml) and opening a pull request. Read the [contributing guide](https://github.com/runkrate/docs/blob/main/CONTRIBUTING.md) first. Product-wide bugs and ideas go to [hub](https://github.com/runkrate/hub).
