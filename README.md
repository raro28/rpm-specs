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
| themes/fluent-gtk-theme | `20250417-9` | GTK theme ([vinceliuice/Fluent-gtk-theme](https://github.com/vinceliuice/Fluent-gtk-theme)), GNOME 50 patches; ships blue, blue-compact, red, red-compact, grey, grey-compact |
| apps/gnome-shell-extension-astra-monitor | `43-1` | GNOME Shell extension, top-bar CPU/GPU/memory/disk/network/sensor monitors ([AstraExt/astra-monitor](https://github.com/AstraExt/astra-monitor)); recommends amdgpu_top |
| apps/gnome-shell-extension-per-monitor-wallpaper | `3.1.2-1` | GNOME Shell extension, per-monitor wallpapers with separate light/dark sets, also during workspace switches and on the lock screen; reader-only (editing GUI is `mural`) ([raro28/per-monitor-wallpaper](https://github.com/raro28/per-monitor-wallpaper)) |
| apps/gnome-shell-extension-user-theme-sync | `0.4.0-1` | GNOME Shell extension, switches GTK3, icon, cursor and shell themes with the light/dark color scheme, libadwaita override switching live with the style, optionally dark while Night Light is active; preferences in Style and Wallpaper pages, the latter embeds the Mural wallpaper editor ([raro28/user-theme-sync](https://github.com/raro28/user-theme-sync)) |
| apps/llama.cpp | `1.1.0-1` | LLM inference, CPU engine + embedded web UI; GPU via `-vulkan`/`-rocm` backend subpackages ([ggml-org/llama.cpp](https://github.com/ggml-org/llama.cpp)) |
| apps/looking-glass-client | `8.0.0~rc1-1` | Looking Glass B8-rc1 client + SELinux subpackage ([gnif/LookingGlass](https://github.com/gnif/LookingGlass)) |
| kernel/looking-glass-kvmfr-kmod | `0.0.12-9` | akmod for the `kvmfr` kernel module ([gnif/LookingGlass](https://github.com/gnif/LookingGlass)) — see [its README](kernel/looking-glass-kvmfr-kmod/README.md) |
| apps/mural | `2.1.0-1` | Per-monitor wallpaper editor (light/dark, default wallpaper per style), standalone GTK4/libadwaita app ([raro28/mural](https://github.com/raro28/mural)); recommends per-monitor-wallpaper ≥ 3.0.0 |
| themes/orchis-gtk-theme | `20260707-3` | GTK theme ([vinceliuice/Orchis-theme](https://github.com/vinceliuice/Orchis-theme)), GNOME 50 patches; ships blue, blue-compact, red, red-compact, grey, grey-compact |
| themes/qogir-gtk-theme | `20250817-7` | GTK theme ([vinceliuice/Qogir-theme](https://github.com/vinceliuice/Qogir-theme)), GNOME 50 patches; single package, no color subpackages (`-t` selects distro branding, not an accent) |
| icons/qogir-icon-theme | `20250215-5` | Icon theme ([vinceliuice/Qogir-icon-theme](https://github.com/vinceliuice/Qogir-icon-theme)); single package, no color subpackages (same reason) |
| icons/tela-circle-icon-theme | `20260707-4` | Icon theme ([vinceliuice/Tela-circle-icon-theme](https://github.com/vinceliuice/Tela-circle-icon-theme)); ships blue, red, grey |
| icons/tela-icon-theme | `20260707-4` | Icon theme ([vinceliuice/Tela-icon-theme](https://github.com/vinceliuice/Tela-icon-theme)); ships blue, red, grey |
| themes/whitesur-gtk-theme | `20260910-1` | GTK theme ([vinceliuice/WhiteSur-gtk-theme](https://github.com/vinceliuice/WhiteSur-gtk-theme)), GNOME 50 patches; ships blue, blue-solid, red, red-solid, grey, grey-solid |
| icons/whitesur-icon-theme | `20260910-1` | Icon theme ([vinceliuice/WhiteSur-icon-theme](https://github.com/vinceliuice/WhiteSur-icon-theme)); ships blue, red, grey |

## Host setup (once)

Install the build toolchain and prepare `~/rpmbuild`:

```bash
sudo dnf install rpm-build rpmdevtools mock rpmlint createrepo_c
sudo usermod -aG mock $USER
# log out / back in (or `newgrp mock`) so the mock group is active
rpmdev-setuptree            # creates ~/rpmbuild/{BUILD,RPMS,SOURCES,SPECS,SRPMS}
```

- `rpm-build`  → `rpmbuild`
- `rpmdevtools` → `spectool` (fetches `Source:` URLs), `rpmdev-setuptree`
- `mock` → clean per-release chroot builder (`fedora-$(rpm -E %fedora)-x86_64`)
- `rpmlint` → the lint gate (`rpmlint -c rpmlint.toml */*/*.spec`, see Linting)
- `createrepo_c` → optional, for local repodata checks

No spec in this repo needs additional BuildRequires on the host — mock auto-installs them inside the chroot from Fedora's main repos.

To upload/rebuild in the COPR (optional): `sudo dnf install copr-cli`, then save
your API token from <https://copr.fedorainfracloud.org/api/> to `~/.config/copr`
(there is no `copr-cli login`; the token file is the auth). Builds are SCM-based
from this repo, so `copr-cli build-package wdm --name <pkg>` rebuilds from git.

## Common build workflow

Same four steps for every spec. From the repo root:

```bash
SPEC=<category>/<spec-dir>/<spec-name>.spec     # e.g. themes/qogir-gtk-theme/qogir-gtk-theme.spec

# 1. (only if the spec has LOCAL source files) copy them into SOURCES
#    See the per-spec table below — most have none.

# 2. Fetch all URL-based Sources into ~/rpmbuild/SOURCES/
spectool -g -R "$SPEC"

# 3. Build the SRPM
rpmbuild -bs "$SPEC"

# 4. Build binary RPMs in a clean chroot for the host's Fedora release
mock -r "fedora-$(rpm -E %fedora)-x86_64" ~/rpmbuild/SRPMS/<srpm-basename>.fc*.src.rpm
# Results: /var/lib/mock/fedora-$(rpm -E %fedora)-x86_64/result/*.rpm

# 5. (optional) install locally
sudo dnf install /var/lib/mock/fedora-$(rpm -E %fedora)-x86_64/result/*.rpm
```

`mock` reads each `Source:` from `~/rpmbuild/SOURCES/`. URLs are NOT fetched at mock time — `spectool` is what populates the cache.

One exception to step 4: `apps/amdgpu_top` builds its Rust dependencies from crates.io and needs `mock -r "fedora-$(rpm -E %fedora)-x86_64" --enable-network <srpm>`. See its section below.

## Per-spec build instructions

### Pure-upstream specs (no local sources)

`Source0` (GitHub tarball) only; canonical 4 steps, nothing to copy:

- `apps/gnome-shell-extension-per-monitor-wallpaper`
- `apps/gnome-shell-extension-user-theme-sync`
- `apps/mural`
- `icons/qogir-icon-theme` (single package; no color subpackages, no patches — see below)

```bash
spectool -g -R icons/qogir-icon-theme/qogir-icon-theme.spec
rpmbuild -bs icons/qogir-icon-theme/qogir-icon-theme.spec
mock -r "fedora-$(rpm -E %fedora)-x86_64" ~/rpmbuild/SRPMS/qogir-icon-theme-20250215-5.fc*.src.rpm
```

`gnome-shell-extension-per-monitor-wallpaper` installs system-wide; each user enables it with `gnome-extensions enable per-monitor-wallpaper@ekthor`. Requires GNOME Shell 51.x (versioned `Requires`). From 3.1.0 it paints the per-monitor wallpapers in workspace-switch animations and on the lock screen (`session-modes` `["user", "unlock-dialog"]`; it hooks `ui/workspaceAnimation.js` and `ui/unlockDialog.js`, shell internals, so no new `Requires`). From 3.0.0 the config holds `light`/`dark` blocks, picked by `org.gnome.desktop.interface color-scheme`; the flat pre-3.0 config is still read, for both styles. Authored in TypeScript, built by CI into the release tarball (Source0); the RPM compiles nothing and has no `BuildRequires`. No explicit `Requires` for Glycin (`gi://Gly` resolves to `Gly-2` on Fedora 45): the chain `gnome-shell → gtk4 → gdk-pixbuf2 → glycin-libs` provides `Gly-2`. To test a dev build on the system-wide install path (login behavior differs from `~/.local/share`), copy `dist/{extension.js,metadata.json}` over the installed files and remove the user symlink; `rpm -V` flags the overwritten files, `sudo dnf reinstall` restores them.

`gnome-shell-extension-user-theme-sync` follows `org.gnome.desktop.interface color-scheme` and applies a per-mode GTK3, icon, cursor and shell theme; enable per user with `gnome-extensions enable user-theme-sync@ekthor`. Authored in TypeScript, built by CI into the release tarball (Source0); the RPM compiles nothing and has no `BuildRequires`. Requires GNOME Shell 51.x (versioned `Requires`), `gsettings-desktop-schemas`, and the stack its preferences process loads: `gtk4`, `libadwaita`, `glycin-libs`, `glycin-gtk4-libs`, `glycin-loaders` (`gnome-shell` does not pull in Glycin). The preferences embed Mural's wallpaper editor, which writes the light/dark config: a conditional `Requires` refuses an installed `gnome-shell-extension-per-monitor-wallpaper` older than 3.0.0. `Recommends`: `gnome-shell-extension-user-theme` (shell-theme target), `gnome-shell-extension-per-monitor-wallpaper >= 3.0.0` (wallpaper section), `mural >= 2.0.0` (Open Mural row, hidden if absent), `gnome-control-center` (Night Light Settings button of the Dark Style Follows Night Light row, hidden if absent). That row reads the `org.gnome.settings-daemon.plugins.color` schema and `org.gnome.SettingsDaemon.Color` over D-Bus; both come from `gnome-settings-daemon`, which `gnome-shell` requires (`rpm -qR gnome-shell`), so no explicit dependency. Mural is bundled into `prefs.js`: `Provides: bundled(nodejs-mural) = 2.1.0`. The GSettings schema XML installs to `%{_datadir}/glib-2.0/schemas` (compiled by glib2's file trigger, as `gnome-shell-extension-user-theme` does); the extension ships no `schemas/` directory, so `Extension.getSettings()` falls back to the global schema source.

```bash
spectool -g -R apps/gnome-shell-extension-user-theme-sync/gnome-shell-extension-user-theme-sync.spec
rpmbuild -bs apps/gnome-shell-extension-user-theme-sync/gnome-shell-extension-user-theme-sync.spec
mock -r "fedora-$(rpm -E %fedora)-x86_64" ~/rpmbuild/SRPMS/gnome-shell-extension-user-theme-sync-0.4.0-1.fc*.src.rpm
```

### amdgpu_top

Rust, built from the `v0.11.5` source tag with upstream's own `package` feature
(`libdrm_link,tui,gui,json`) — that feature exists for packagers: it is the
default set minus `git_version`, which reads a `.git` a release tarball has not
got. Licensed `MIT AND OFL-1.1`: the GUI front end embeds the BIZ UDGothic font,
so both license files ship.

**This is the only spec that needs network during the build.** Its crates are not
vendored and cannot come from Fedora's `rust-*` packages, because
`libdrm_amdgpu_sys` is pinned to a git revision rather than a crates.io release.
`cargo build --locked` fetches them, held to the exact versions and checksums in
`Cargo.lock`, so the build stays reproducible without being hermetic. Vendoring
the alternative would mean carrying 523 crates (74 MB compressed) as a source.

```bash
cp apps/amdgpu_top/amdgpu_top.desktop apps/amdgpu_top/*.patch ~/rpmbuild/SOURCES/
spectool -g -R apps/amdgpu_top/amdgpu_top.spec
rpmbuild -bs apps/amdgpu_top/amdgpu_top.spec
mock -r "fedora-$(rpm -E %fedora)-x86_64" --enable-network ~/rpmbuild/SRPMS/amdgpu_top-0.11.5-2.fc*.src.rpm
```

Plain `mock` fails here: it sets `rpmbuild_networking` and `use_host_resolv` to
`False` by default, so cargo cannot resolve crates.io. The COPR needs no change —
`raro28/wdm` has `enable_net` set. Upstream's `[profile.release]` sets
`strip = true`, but Fedora's `%build_rustflags` exports `-Cstrip=none`, which
wins, so the normal debuginfo packages are produced and no `debug_package`
override is needed.

Ships **one** desktop entry, the local `amdgpu_top.desktop` (`Source1`,
installed with `desktop-file-install` like `looking-glass-client`'s). Upstream's
two entries are `AMDGPU TOP (GUI)` and `AMDGPU TOP (TUI)` — 16 characters
differing only in the token the GNOME app grid truncates, so both render as
`AMDGPU TOP (...`. Ours is `AMD GPU`, with the terminal and SMI views as
right-click actions. Those actions run through `xdg-terminal-exec` (a hard
`Requires`) because `desktop-file-validate` rejects `Terminal=true` outside the
`[Desktop Entry]` group. `metainfo-single-launchable.patch` drops the metainfo's
launchable for the entry no longer shipped. Also ships the man page and the
AppStream metainfo. Carries a `%check`: `desktop-file-validate` on the entry and
`appstreamcli validate` on the metainfo.

### gnome-shell-extension-astra-monitor

Top-bar system monitor, authored in TypeScript. Unlike the other TypeScript
packages here, the RPM compiles it: `Source0` is the `v42` source tag and
`%build` runs Fedora's `tsc` (`BuildRequires: typescript glib2-devel gettext
unzip`). `tsc` exits non-zero — the `@girs/*` ambient type packages are npm-only,
so every `gi://` and `resource://` import is reported unresolved — but emission is
unaffected.

`Source1` is upstream's CI-built release zip. It is never installed: `%check`
uses it as ground truth and asserts that the 68 emitted `.js` files and the 7
compiled `.mo` catalogs are byte-identical to it, so a divergent `tsc` emit fails
the build.

Installs system-wide; enable per user with `gnome-extensions enable
monitor@astraext.github.io`. Catalogs go to `%{_datadir}/locale` via
`%find_lang`, matching Fedora's own extension packages (`dash-to-panel`,
`appindicator`, `just-perfection`) — the shell binds the gettext domain there for
extensions installed in its prefix. Requires GNOME Shell 45–51 (the range
`metadata.json` declares). `Recommends`: `libgtop2` (GTop data source),
`lm_sensors` (the `sensors` command, the only temperature/fan/voltage source) and
`nethogs` (per-process network I/O; needs root or `cap_net_admin`+`cap_net_raw`).
`amdgpu_top` is in no Fedora repo, so AMD GPU stats come from `amdgpu` sysfs.

```bash
SPEC=apps/gnome-shell-extension-astra-monitor/gnome-shell-extension-astra-monitor.spec
spectool -g -R "$SPEC"
rpmbuild -bs "$SPEC"
mock -r "fedora-$(rpm -E %fedora)-x86_64" ~/rpmbuild/SRPMS/gnome-shell-extension-astra-monitor-43-1.fc*.src.rpm
```

### mural

Standalone GTK4/libadwaita editor for the config the `gnome-shell-extension-per-monitor-wallpaper` reader paints from. Authored in TypeScript, built by CI into the release tarball (`Source0`, which also bundles the man page and `LICENSE`); the RPM compiles nothing and has no local sources. Carries a `%check` (`desktop-file-validate` + `appstreamcli validate`; `BuildRequires: desktop-file-utils appstream`, auto-installed in the chroot). Runtime `Requires`: `gjs`, `gtk4`, `libadwaita`, `glycin-libs`, `glycin-gtk4-libs`, `glycin-loaders`, `hicolor-icon-theme`. 2.0.0 writes only the light/dark config, which `gnome-shell-extension-per-monitor-wallpaper` reads from 3.0.0 on: `Recommends: gnome-shell-extension-per-monitor-wallpaper >= 3.0.0`, plus a conditional `Requires` that refuses an installed older extension (mural itself works with any reader of the format).

```bash
spectool -g -R apps/mural/mural.spec
rpmbuild -bs apps/mural/mural.spec
mock -r "fedora-$(rpm -E %fedora)-x86_64" ~/rpmbuild/SRPMS/mural-2.1.0-1.fc*.src.rpm
```

### vinceliuice GTK themes (GNOME 50 patches, color subpackages)

`themes/colloid-gtk-theme`, `themes/fluent-gtk-theme`, `themes/orchis-gtk-theme`, `themes/qogir-gtk-theme`, `themes/whitesur-gtk-theme`. Each carries downstream GNOME 50 patches (local files, stage in `SOURCES/`) and a `%check` (`BuildRequires: gtk4 python3-gobject-base`, auto-installed in the chroot) — see Linting below for the gate counts (4, except fluent-gtk-theme's 3). Four of the five split into color subpackages (`colloid`/`fluent`/`orchis`: blue, blue-compact, red, red-compact, grey, grey-compact; `whitesur-gtk`: blue, blue-solid, red, red-solid, grey, grey-solid); `qogir-gtk-theme` ships a single package — its `-t` flag selects distro branding, not an accent color.

| Spec | Patches |
|---|---|
| themes/colloid-gtk-theme | gnome50-selectors, gnome50-appearance, fix-fsf-address |
| themes/fluent-gtk-theme | gnome50-selectors, gnome50-appearance, fix-shell-bg-position |
| themes/orchis-gtk-theme | gnome50-selectors, gnome50-appearance, fix-gtk4-define-color, fix-shell-bg-position |
| themes/qogir-gtk-theme | gnome50-selectors, gnome50-appearance |
| themes/whitesur-gtk-theme | gnome50-selectors, gnome50-appearance, fix-fsf-address, fix-shell-bg-position |

**Patch basenames collide across specs**: all 5 GTK themes above ship `gnome50-selectors.patch` and `gnome50-appearance.patch`; the 3 icon themes below ship `fix-dangling-symlinks.patch`. `~/rpmbuild/SOURCES/` is flat, so copying patches for more than one spec at a time silently overwrites and a later spec builds against an earlier spec's patch — it fails as a bogus "hunk FAILED", not as a staging error. **Stage and build one spec at a time.**

Example (`themes/qogir-gtk-theme`):

```bash
cp themes/qogir-gtk-theme/*.patch ~/rpmbuild/SOURCES/
spectool -g -R themes/qogir-gtk-theme/qogir-gtk-theme.spec
rpmbuild -bs themes/qogir-gtk-theme/qogir-gtk-theme.spec
mock -r "fedora-$(rpm -E %fedora)-x86_64" ~/rpmbuild/SRPMS/qogir-gtk-theme-20250817-7.fc*.src.rpm
```

Patch reference:

- `gnome50-selectors.patch` — styles GNOME 50 login `.a11y-button` and notification `.message-list-clear-button` with the theme's own button styling (additive sibling selectors, inert on GNOME < 49).
- `gnome50-appearance.patch` — GNOME 50 native geometry: `.login-dialog-bottom-button-group` 32px/16px, `.message-list-clear-button` `border-radius: 999px`.
- `fix-fsf-address.patch` (colloid, whitesur) — replaces the outdated FSF postal address in the upstream `gnome-shell.css` GPL header with the canonical URL form (clears rpmlint `incorrect-fsf-address`).
- `fix-gtk4-define-color.patch` (orchis) — the libadwaita build emitted `@define-color theme_{,unfocused_}selected_bg_color var(--accent-bg-color)`, which GTK's `@define-color` rejects; references the defined `@accent_color` in the libadwaita case only (the GTK3 literal is untouched).
- `fix-shell-bg-position.patch` (fluent, orchis, whitesur) — the upstream `#panelActivities` rule sets `background-position: center center`, a keyword St's shell CSS engine cannot parse (logged at runtime as `Ignoring length property that isn't a number`); St drops it and falls back to `0 0`, so setting `0 0` explicitly is pixel-identical and silences the warning.

### vinceliuice icon themes with a patch (dangling-symlink fix)

`icons/tela-icon-theme`, `icons/tela-circle-icon-theme`, `icons/whitesur-icon-theme`. Each carries one local patch, `fix-dangling-symlinks.patch` (repoints upstream aliases that `install.sh` leaves broken), and a `%check` — see Linting below for the 2 gates. `tela`/`tela-circle` split into blue/red/grey; `whitesur-icon` also splits into blue/red/grey. Same one-spec-at-a-time staging rule as above (basename collides across these three).

```bash
cp icons/tela-icon-theme/*.patch ~/rpmbuild/SOURCES/
spectool -g -R icons/tela-icon-theme/tela-icon-theme.spec
rpmbuild -bs icons/tela-icon-theme/tela-icon-theme.spec
mock -r "fedora-$(rpm -E %fedora)-x86_64" ~/rpmbuild/SRPMS/tela-icon-theme-20260707-4.fc*.src.rpm
```

### llama.cpp

No local sources, but two URL sources, and they come from **different tags on purpose**. Upstream cuts semver releases (`vX.Y.Z`) alongside its rolling nightly build tags (`bNNNN`); the semver release carries no assets at all, just a `nightly-tag.txt` naming the nightly it was cut from. So `Source0` is the `v%{version}` source tarball and `Source1` is the prebuilt `llama-bNNNN-ui.tar.gz` web-UI bundle from that *nightly* release — extracted into `tools/ui/dist` during `%prep` so the server embeds the SvelteKit UI without pulling nodejs/npm into the build. Both tags are the same commit (`v1.1.0` and `b12774` are both `1715275`). `spectool -g -R` fetches both.

One SRPM builds three coexisting binary RPMs off the `GGML_BACKEND_DL` module layout (`-DGGML_VULKAN=ON -DGGML_HIP=ON` in a single pass):

- **`llama.cpp`** (base) — `llama-cli`, `llama-server` (with web UI), `llama-bench`, `llama-quantize` etc. plus the CPU backend (all x86-64 variants, runtime-dispatched). No GPU dependency; `Recommends: llama.cpp-vulkan` so a bare install stays GPU-accelerated.
- **`llama.cpp-vulkan`** — the `libggml-vulkan.so` dlopen module; `Recommends: mesa-vulkan-drivers` (RADV/ANV for AMD/Intel, NVIDIA proprietary). Portable across vendors.
- **`llama.cpp-rocm`** — the `libggml-hip.so` dlopen module built for `GPU_TARGETS=gfx1030` (RDNA2, RX 6800/6900 XT); auto-pulls rocBLAS/hipBLAS. The gfx1030 kernels compile ahead-of-time from the ISA string, so no GPU is needed to build (or in COPR).

ggml loads whichever backend modules are installed and enumerates all their devices; the backends coexist, and RPM's soname-based dep generation isolates each GPU stack to its own subpackage. The `-rocm` gfx target is a one-line `%global amdgpu_targets` macro.

```bash
spectool -g -R apps/llama.cpp/llama.cpp.spec
rpmbuild -bs apps/llama.cpp/llama.cpp.spec
mock -r "fedora-$(rpm -E %fedora)-x86_64" ~/rpmbuild/SRPMS/llama.cpp-1.1.0-1.fc*.src.rpm
```

Through `0^b10333-1` this package tracked the nightly build tags, and the SRPM
filename needed a `\^` shell-escape. It now follows the semver releases, so the
caret is gone; `0^b10333 < 0.4.0`, so the change upgrades cleanly.

To bump it: take the new `vX.Y.Z` from
<https://github.com/ggml-org/llama.cpp/releases>, set `Version`, then read
`https://github.com/ggml-org/llama.cpp/releases/download/vX.Y.Z/nightly-tag.txt`
and set `%global build_num` from the `bNNNN` it names — that tag is where the UI
bundle lives and what `LLAMA_BUILD_NUMBER` reports.

### looking-glass-client

Builds two installable RPMs: `looking-glass-client` and `looking-glass-client-selinux`. No debuginfo/debugsource: B8's client CMakeLists strips the binary itself in a POST_BUILD step, so `find-debuginfo` has nothing to collect and the spec sets `%global debug_package %{nil}` (B7 produced them; B8 does not).

**Local sources** to stage before `spectool`:

```
apps/looking-glass-client/10-looking-glass-client.conf
apps/looking-glass-client/looking-glass-client.desktop
apps/looking-glass-client/looking-glass-client.te
apps/looking-glass-client/looking-glass-client.fc
```

**Upstream tarball gotcha**: GitHub's tag-archive of `gnif/LookingGlass` does not recurse into git submodules. The spec declares `Source10..18` for each submodule pinned to its gitlink SHA, and `spectool` fetches all of them. B8 nests the GUI submodules — `cimgui` and `cimplot` live under `repos/gui/`, `imgui` inside `cimgui`, `implot` inside `cimplot` — so `%prep` unpacks into those paths. `wayland-protocols` tracks the `quantum5` GitHub fork (not gitlab.freedesktop.org). No downstream patches (the nettle 4.0 fix is upstream in B8's PureSpice).

```bash
cp apps/looking-glass-client/{10-looking-glass-client.conf,looking-glass-client.desktop,looking-glass-client.te,looking-glass-client.fc} \
   ~/rpmbuild/SOURCES/
spectool -g -R apps/looking-glass-client/looking-glass-client.spec
rpmbuild -bs apps/looking-glass-client/looking-glass-client.spec
mock -r "fedora-$(rpm -E %fedora)-x86_64" ~/rpmbuild/SRPMS/looking-glass-client-8.0.0~rc1-1.fc*.src.rpm
```

To bump the upstream version, update `%global upstream_tag` in the spec and refresh the nine submodule SHAs from the tag's own gitlinks:

```bash
git ls-tree -r <new-tag> | grep ^160000   # top-level submodules, in a clone of gnif/LookingGlass
git ls-tree <cimgui_sha>  imgui            # nested, in a clone of cimgui/cimgui
git ls-tree <cimplot_sha> implot           # nested, in a clone of cimgui/cimplot
```

### looking-glass-kvmfr-kmod

akmod for the `kvmfr` kernel module. Builds four RPMs:

- `akmod-kvmfr` (source-shipping)
- `kmod-kvmfr` (meta)
- `kvmfr-kmod-common` (modprobe.d + udev + modules-load.d + LICENSE)
- `kvmfr-kmod-selinux` (targeted SELinux policy)

The `.ko` is **not** compiled at mock/COPR time — the akmods service rebuilds it on each user's machine against their installed kernel.

**Local sources** to stage before `spectool`:

```
kernel/looking-glass-kvmfr-kmod/kvmfr.conf
kernel/looking-glass-kvmfr-kmod/99-kvmfr.rules
kernel/looking-glass-kvmfr-kmod/kvmfr.te
kernel/looking-glass-kvmfr-kmod/kvmfr.fc
kernel/looking-glass-kvmfr-kmod/kvmfr-modules-load.conf
kernel/looking-glass-kvmfr-kmod/0001-add-module-description.patch
```

```bash
cp kernel/looking-glass-kvmfr-kmod/{kvmfr.conf,99-kvmfr.rules,kvmfr.te,kvmfr.fc,kvmfr-modules-load.conf,0001-add-module-description.patch} \
   ~/rpmbuild/SOURCES/
spectool -g -R kernel/looking-glass-kvmfr-kmod/looking-glass-kvmfr-kmod.spec
rpmbuild -bs kernel/looking-glass-kvmfr-kmod/looking-glass-kvmfr-kmod.spec
mock -r "fedora-$(rpm -E %fedora)-x86_64" ~/rpmbuild/SRPMS/looking-glass-kvmfr-kmod-0.0.12-9.fc*.src.rpm
```

After installing, `/dev/kvmfr0` needs **two manual host configuration steps** (libvirt cgroup ACL + VM XML cutover) the package cannot do for you — see [kernel/looking-glass-kvmfr-kmod/README.md](kernel/looking-glass-kvmfr-kmod/README.md) for the full setup, verification, rollback, and SELinux details.

## Quick reference: which specs need local sources?

| Spec | Local sources? | URL sources? |
|---|---|---|
| apps/amdgpu_top | **Yes** — 1 desktop entry + 1 patch | Source0 only — **but needs `mock --enable-network`** |
| icons/qogir-icon-theme | No | Source0 only |
| apps/gnome-shell-extension-astra-monitor | No | Source0 + Source1 (upstream release zip, `%check` ground truth) |
| apps/gnome-shell-extension-per-monitor-wallpaper | No | Source0 only |
| apps/gnome-shell-extension-user-theme-sync | No | Source0 only |
| apps/llama.cpp | No | Source0 + Source1 (web-UI bundle) |
| apps/mural | No | Source0 only |
| 5 vinceliuice GTK themes (`themes/`) | **Yes** — 2–4 patches | Source0 only |
| icons/tela-icon-theme, icons/tela-circle-icon-theme, icons/whitesur-icon-theme | **Yes** — 1 patch (fix-dangling-symlinks.patch) | Source0 only |
| apps/looking-glass-client | **Yes** — 4 files, no patches | Source0 + 9 submodule URLs |
| kernel/looking-glass-kvmfr-kmod | **Yes** — 5 files + 1 patch | Source0 only |

When sources drift between the spec directory and `~/rpmbuild/SOURCES/`, the build silently uses the stale copies. Re-copying before `rpmbuild -bs` is cheap insurance.

## Linting

All specs are kept at **zero rpmlint warnings**. Run from the repo root with the
bundled config:

```bash
sudo dnf install rpmlint        # once
rpmlint -c rpmlint.toml */*/*.spec
# expect: 0 errors, 0 warnings, 0 badness
```

`-c rpmlint.toml` adds repo-local filters on top of Fedora's defaults, including
these added in the theme/icon color-subpackage split:

- `no-%check-section` — suppressed for the 3 specs with no test to run (the
  kvmfr akmod, the per-monitor-wallpaper and user-theme-sync extensions). All 9 vinceliuice
  theme/icon specs, plus llama.cpp, looking-glass-client, mural,
  gnome-shell-extension-astra-monitor and amdgpu_top, carry a real `%check`.
- `spelling-error` — this branch adds `nana`/`materia` to the filtered word
  list: `orchis-gtk-theme`'s `%description` credits the upstream projects it's
  based on (`nana-4`, `materia-theme`) — proper nouns, not misspellings. It also
  adds `fdinfo`/`smi`/`gui` for `amdgpu_top`: the kernel `fdinfo` interface it
  reads, plus the literal `--smi`/`--gui` flags its `%description` documents
  (rpmlint strips the dashes and spell-checks what is left).
- `no-documentation` for the vinceliuice theme family (`colloid|fluent|orchis|
  qogir|tela|tela-circle|whitesur` `-gtk|icon-theme`) — the color/size
  subpackages ship `%license` only (in `tela-circle`'s case, not even that);
  rpmlint's documentation check doesn't accept `%license` as satisfying it.
- `dangling-relative-symlink` for `qogir-icon-theme` and `whitesur-icon-theme` —
  both alias whole `-light`/`-dark`/`Light`/`Dark` directories via directory
  symlinks; rpmlint doesn't resolve through the intermediate directory symlink
  to check the real target. Verified 0 broken on disk (`find -xtype l` over the
  extracted tree) for every flagged path.
- `explicit-lib-dependency (libadwaita|glycin-libs|glycin-gtk4-libs)` — mural and
  the user-theme-sync preferences are noarch GJS code, so RPM generates no
  automatic dependencies; their runtime GObject-Introspection deps must be
  explicit, and none of these packages expose a `typelib()` provide to depend on
  instead. False positive for these packages.

The `%check` gates: four of the 5 GTK themes (colloid, orchis, qogir-gtk,
whitesur-gtk) run 4 — GTK4 CSS parse through the real engine
(`GtkCssProvider`), a GNOME 50 shell-selector node-gate, a component-strip gate,
and a DPI-directory gate. `fluent-gtk-theme` runs 3: it has no DPI axis (no
`-hdpi`/`-xhdpi` output), so no DPI gate. The 4 icon themes (qogir-icon, tela, tela-circle,
whitesur-icon) each run 2 — an `index.theme`-presence gate and a
zero-dangling-symlink gate. `amdgpu_top` runs 2 — `desktop-file-validate` on its
desktop entry and `appstreamcli validate` on its AppStream metainfo.
`gnome-shell-extension-astra-monitor` runs 3 — a
byte-identity gate on the 68 compiled `.js` files and one on the 7 `.mo`
catalogs, both against upstream's release artifact (`Source1`), plus an assert
that `metadata.json` still declares shell 50. Every other warning class is fixed in the specs
(`%setup -q`/`%autosetup`, an explicit `%build`, `%%`-escaped `%changelog`
macros), so a plain `rpmlint */*/*.spec` only surfaces the filtered
`no-%check-section` (3 specs).

## COPR

All 17 packages build by **SCM/rpkg**, not from uploaded SRPMs: each clones
`https://github.com/raro28/rpm-specs` at `main` and builds
`<subdirectory>/<spec-name>.spec`. A merge to `main` is therefore what a rebuild
picks up (build and lint locally on the change's branch, merge its PR, then trigger
the build), and **moving a spec's directory breaks that package** until it is
re-pointed:

```bash
copr-cli add-package-scm raro28/wdm --name <pkg> \
  --clone-url https://github.com/raro28/rpm-specs --commit main \
  --subdir <category>/<spec-dir> --spec <spec-name>.spec --type git --method rpkg
copr-cli build-package raro28/wdm --name <pkg> --nowait   # auto_rebuild is off
```

(`edit-package-scm` takes the same arguments for an existing package.)

The chroot matches `mock -r "fedora-$(rpm -E %fedora)-x86_64"` with **one deliberate difference**:
the project has `enable_net` set, so COPR builds have network access and local mock
does not. Only `apps/amdgpu_top` relies on it — it resolves Rust crates at build
time — and locally that one needs `mock --enable-network`. Everything else builds
identically in both.

After a build succeeds, use `dnf --refresh` to see it: on dnf5 neither
`dnf clean metadata` nor `dnf makecache` invalidates the cached repodata, so
`dnf -q --refresh repoquery --repo=raro28-wdm <pkg>` is what confirms publication.

## Repo layout

```
.
├── README.md                              # this file
├── rpmlint.toml                           # repo-local rpmlint filter (see Linting)
├── themes/                                # GTK themes (colloid, fluent, orchis, qogir, whitesur)
│   └── <spec-dir>/
├── icons/                                 # icon themes (qogir, tela, tela-circle, whitesur)
│   └── <spec-dir>/
├── apps/                                  # standalone apps (amdgpu_top, astra-monitor,
│   └── <spec-dir>/                        # mural, per-monitor-wallpaper, user-theme-sync,
│                                          # looking-glass-client, llama.cpp)
├── kernel/                                # kernel modules (looking-glass-kvmfr-kmod)
│   └── <spec-dir>/
│       ├── <spec-name>.spec
│       ├── README.md                      # only where extra runtime/cutover docs apply
│       └── [local source files referenced as SourceN]
└── docs/                                   # design specs, plans, research (not packaged)
```

Each spec directory (`<category>/<spec-dir>/`) is self-contained: the spec plus the local source files it references.
