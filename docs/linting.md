# Linting

The rpmlint gate for all specs: the repo-local filters in `rpmlint.toml` and the `%check` gates the specs carry.

All specs are kept at **zero rpmlint warnings**. Run from the repo root with the
bundled config:

```bash
sudo dnf install rpmlint        # once
rpmlint -c rpmlint.toml */*/*.spec
# expect: 0 errors, 0 warnings, 0 badness
```

`scripts/lint.sh` runs the same command and fails unless it reports `0 errors, 0 warnings`.
CI runs it in a `fedora:45` container (`.github/workflows/ci.yml`, job `lint`) with
`glibc-langpack-en` installed: without the `en_US.UTF-8` locale, the `amdgpu_top` and
`looking-glass-kvmfr-kmod` specs each produce a `specfile-warning` (`setlocale: LC_ALL`).

`-c rpmlint.toml` adds repo-local filters on top of Fedora's defaults, including
these added in the theme/icon color-subpackage split:

- `no-%check-section` — suppressed for the 3 specs with no test to run (the
  kvmfr akmod, the [per-monitor-wallpaper](https://github.com/raro28/per-monitor-wallpaper) and
  [user-theme-sync](https://github.com/raro28/user-theme-sync) extensions). All 11 vinceliuice
  theme/icon specs, plus phinger-cursor-theme, llama.cpp, looking-glass-client, [mural](https://github.com/raro28/mural),
  gnome-shell-extension-astra-monitor and amdgpu_top, carry a real `%check`.
- `spelling-error` — the filter adds `nana`/`materia` to the word
  list: `orchis-gtk-theme`'s `%description` credits the upstream projects it's
  based on (`nana-4`, `materia-theme`) — proper nouns, not misspellings. It also
  adds `fdinfo`/`smi`/`gui` for `amdgpu_top`: the kernel `fdinfo` interface it
  reads, plus the literal `--smi`/`--gui` flags its `%description` documents
  (rpmlint strips the dashes and spell-checks what is left).
- `no-documentation` for the vinceliuice theme family (`colloid|fluent|mactahoe|orchis|
  qogir|tela|tela-circle|whitesur` `-gtk|icon-theme`) — the color/size
  subpackages ship `%license` only (in `tela-circle`'s case, not even that);
  rpmlint's documentation check doesn't accept `%license` as satisfying it. Also
  filtered for `phinger-cursor-theme` (cursor themes and `%license` only; upstream
  ships no docs in the release asset). The check fires on built RPMs, not on specs.
- `dangling-relative-symlink` for `mactahoe-icon-theme`, `qogir-icon-theme` and
  `whitesur-icon-theme` — all alias whole `-light`/`-dark`/`Light`/`Dark` directories via directory
  symlinks; rpmlint doesn't resolve through the intermediate directory symlink
  to check the real target. Verified 0 broken on disk (`find -xtype l` over the
  extracted tree) for every flagged path.
- `explicit-lib-dependency (libadwaita|glycin-libs|glycin-gtk4-libs)` — [mural](https://github.com/raro28/mural) and
  the [user-theme-sync](https://github.com/raro28/user-theme-sync) preferences are noarch GJS code, so RPM generates no
  automatic dependencies; their runtime GObject-Introspection deps must be
  explicit, and none of these packages expose a `typelib()` provide to depend on
  instead. False positive for these packages.

The `%check` gates: five of the 6 GTK themes (colloid, mactahoe-gtk, orchis, qogir-gtk,
whitesur-gtk) run 4 — GTK4 CSS parse through the real engine
(`GtkCssProvider`), a GNOME 50 shell-selector node-gate, a component-strip gate,
and a DPI-directory gate. `fluent-gtk-theme` runs 3: it has no DPI axis (no
`-hdpi`/`-xhdpi` output), so no DPI gate. The 5 icon themes (mactahoe-icon,
qogir-icon, tela, tela-circle, whitesur-icon) each run 2 — an `index.theme`-presence gate and a
zero-dangling-symlink gate. `phinger-cursor-theme` runs 4 — `index.theme` presence
(4 themes), Xcursor (core names, `Xcur` magic), `cursors_scalable` (every
`metadata.json` parses as JSON and names existing SVGs; the GNOME 51 shape names
resolve) and zero dangling symlinks. `amdgpu_top` runs 2 — `desktop-file-validate` on its
desktop entry and `appstreamcli validate` on its AppStream metainfo.
`gnome-shell-extension-astra-monitor` runs 3 — a
byte-identity gate on the 68 compiled `.js` files and one on the 7 `.mo`
catalogs, both against upstream's release artifact (`Source1`), plus an assert
that `metadata.json` still declares shell 50. Every other warning class is fixed in the specs
(`%setup -q`/`%autosetup`, an explicit `%build`, `%%`-escaped `%changelog`
macros), so a plain `rpmlint */*/*.spec` only surfaces the filtered
`no-%check-section` (3 specs).
