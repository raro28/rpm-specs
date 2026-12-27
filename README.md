# rpm-specs

RPM spec files for Fedora packages I maintain in the COPR
[raro28/wdm](https://copr.fedorainfracloud.org/coprs/raro28/wdm/).
Specs are grouped by category (`themes/`, `icons/`, `apps/`, `kernel/`); each
package lives in `<category>/<spec-dir>/`.

## Specs in this repo

| Spec | Current build | What it ships |
|---|---|---|
| apps/amdgpu_top | `0.11.5-2` | AMD GPU monitor — TUI, SMI, GUI and JSON modes ([Umio-Yasuno/amdgpu_top](https://github.com/Umio-Yasuno/amdgpu_top)) |
| themes/colloid-gtk-theme | `20260808-1` | GTK theme ([vinceliuice/Colloid-gtk-theme](https://github.com/vinceliuice/Colloid-gtk-theme)), GNOME 50 patches; ships blue, blue-compact, red, red-compact, grey, grey-compact |
| themes/fluent-gtk-theme | `20261226-1` | GTK theme ([vinceliuice/Fluent-gtk-theme](https://github.com/vinceliuice/Fluent-gtk-theme)), GNOME 50 patches; ships blue, blue-compact, red, red-compact, grey, grey-compact |
| apps/gnome-shell-extension-astra-monitor | `43-1` | GNOME Shell extension, top-bar CPU/GPU/memory/disk/network/sensor monitors ([AstraExt/astra-monitor](https://github.com/AstraExt/astra-monitor)); recommends amdgpu_top |
| apps/gnome-shell-extension-per-monitor-wallpaper | `3.1.2-1` | GNOME Shell extension, per-monitor wallpapers with separate light/dark sets, also during workspace switches and on the lock screen; reader-only (editing GUI is `mural`) ([raro28/per-monitor-wallpaper](https://github.com/raro28/per-monitor-wallpaper)) |
| apps/gnome-shell-extension-user-theme-sync | `0.4.1-1` | GNOME Shell extension, switches GTK3, icon, cursor and shell themes with the light/dark color scheme, libadwaita override switching live with the style, optionally dark while Night Light is active; preferences in Style and Wallpaper pages, the latter embeds the [Mural](https://github.com/raro28/mural) wallpaper editor ([raro28/user-theme-sync](https://github.com/raro28/user-theme-sync)) |
| apps/llama.cpp | `1.2.0-1` | LLM inference, CPU engine + embedded web UI; GPU via `-vulkan`/`-rocm` backend subpackages ([ggml-org/llama.cpp](https://github.com/ggml-org/llama.cpp)) |
| apps/looking-glass-client | `8.0.0~rc1-3` | Looking Glass B8-rc1 client (with bundled-component license texts and notices) + SELinux subpackage ([gnif/LookingGlass](https://github.com/gnif/LookingGlass)) |
| kernel/looking-glass-kvmfr-kmod | `0.0.12-9` | akmod for the `kvmfr` kernel module ([gnif/LookingGlass](https://github.com/gnif/LookingGlass)) — see [its README](kernel/looking-glass-kvmfr-kmod/README.md) |
| themes/mactahoe-gtk-theme | `20260910-2` | GTK theme ([vinceliuice/MacTahoe-gtk-theme](https://github.com/vinceliuice/MacTahoe-gtk-theme)), GNOME 50 patches; ships blue, blue-solid, red, red-solid, grey, grey-solid |
| icons/mactahoe-icon-theme | `20260910-2` | Icon theme ([vinceliuice/MacTahoe-icon-theme](https://github.com/vinceliuice/MacTahoe-icon-theme)); ships blue, red, grey, with the MacTahoe cursors in blue; + downstream `folder-projects-symbolic` (sidebar fix) |
| apps/mural | `2.2.0-1` | Per-monitor wallpaper editor (light/dark, default wallpaper per style), standalone GTK4/libadwaita app ([raro28/mural](https://github.com/raro28/mural)); recommends [per-monitor-wallpaper](https://github.com/raro28/per-monitor-wallpaper) ≥ 3.0.0 |
| themes/orchis-gtk-theme | `20260707-4` | GTK theme ([vinceliuice/Orchis-theme](https://github.com/vinceliuice/Orchis-theme)), GNOME 50 patches; ships blue, blue-compact, red, red-compact, grey, grey-compact |
| icons/phinger-cursor-theme | `2.2-1` | Cursor theme ([phisch/phinger-cursors](https://github.com/phisch/phinger-cursors)), prebuilt release asset; ships light, dark and their left-handed variants as Xcursor and scalable SVG, single package |
| themes/qogir-gtk-theme | `20250817-7` | GTK theme ([vinceliuice/Qogir-theme](https://github.com/vinceliuice/Qogir-theme)), GNOME 50 patches; single package, no color subpackages (`-t` selects distro branding, not an accent) |
| icons/qogir-icon-theme | `20250215-5` | Icon theme ([vinceliuice/Qogir-icon-theme](https://github.com/vinceliuice/Qogir-icon-theme)); single package, no color subpackages (same reason) |
| icons/tela-circle-icon-theme | `20260707-5` | Icon theme ([vinceliuice/Tela-circle-icon-theme](https://github.com/vinceliuice/Tela-circle-icon-theme)); ships blue, red, grey |
| icons/tela-icon-theme | `20260707-4` | Icon theme ([vinceliuice/Tela-icon-theme](https://github.com/vinceliuice/Tela-icon-theme)); ships blue, red, grey |
| themes/whitesur-gtk-theme | `20260910-3` | GTK theme ([vinceliuice/WhiteSur-gtk-theme](https://github.com/vinceliuice/WhiteSur-gtk-theme)), GNOME 50 patches; ships blue, blue-solid, red, red-solid, grey, grey-solid |
| icons/whitesur-icon-theme | `20260910-1` | Icon theme ([vinceliuice/WhiteSur-icon-theme](https://github.com/vinceliuice/WhiteSur-icon-theme)); ships blue, red, grey |

Build, lint and COPR details live in `docs/`:

- [docs/building.md](docs/building.md) — host setup, common build workflow, per-spec build instructions, quick reference of local sources
- [docs/linting.md](docs/linting.md) — rpmlint gate, repo-local filters, `%check` gates
- [docs/copr.md](docs/copr.md) — COPR SCM/rpkg setup, build-time network access, checking a published build
- [docs/vinceliuice-gtk-themes.md](docs/vinceliuice-gtk-themes.md) — GNOME 50 coverage and `%check` ground truth for the six vinceliuice GTK themes

## Install

The COPR builds Fedora 45 x86_64. Enable it, then install any package built from the specs above, e.g. `mural`:

```bash
sudo dnf copr enable raro28/wdm
sudo dnf install mural
```

## Repo layout

```
.
├── README.md                              # this file
├── LICENSE                                # MIT, covers the packaging files authored here
├── rpmlint.toml                           # repo-local rpmlint filter (see docs/linting.md)
├── scripts/lint.sh                        # lint gate, also run by CI (.github/workflows/)
├── themes/                                # GTK themes (colloid, fluent, mactahoe, orchis, qogir, whitesur)
│   └── <spec-dir>/
├── icons/                                 # icon and cursor themes (mactahoe, phinger, qogir, tela, tela-circle, whitesur)
│   └── <spec-dir>/
├── apps/                                  # standalone apps (amdgpu_top, astra-monitor,
│   └── <spec-dir>/                        # mural, per-monitor-wallpaper, user-theme-sync,
│                                          # looking-glass-client, llama.cpp)
├── kernel/                                # kernel modules (looking-glass-kvmfr-kmod)
│   └── <spec-dir>/
│       ├── <spec-name>.spec
│       ├── README.md                      # only where extra runtime/cutover docs apply
│       └── [local source files referenced as SourceN]
└── docs/                                   # build, lint and COPR reference; specs, plans, research (not packaged)
```

Each spec directory (`<category>/<spec-dir>/`) is self-contained: the spec plus the local source files it references.

## License

The spec files and other packaging files authored in this repository are licensed under the [MIT license](LICENSE).

Patches (`*.patch`) are derivative works of the upstream project they modify. They are licensed under that
project's license, as recorded in the `License:` tag of the spec that applies them; the MIT license above does not
apply to them. The packaged software keeps its own upstream license.
