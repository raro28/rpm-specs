Name:           mactahoe-icon-theme
Version:        20260910
Release:        2%{?dist}
Summary:        A macOS Tahoe-like icon theme for Linux desktops
BuildArch:      noarch

# COPYING (and cursors/LICENSE) is the GPL-3.0 text; GitHub reports GPL-3.0. No file
# names a version, so GPL-3.0 section 14 lets the recipient choose any version:
# -or-later, as the whitesur-icon-theme sibling with the identical COPYING. The SVGs
# carry only Inkscape's empty cc:Work metadata (no cc:license), and the prebuilt
# cursors fall under cursors/LICENSE (GPL-3.0).
License:        GPL-3.0-or-later

%define dname MacTahoe-icon-theme
%define dversion 2026-09-10
URL:            https://github.com/vinceliuice/%{dname}
Source0:        https://github.com/vinceliuice/%{dname}/archive/refs/tags/%{dversion}.tar.gz#/%{dname}-%{dversion}.tar.gz

BuildRequires:  gtk-update-icon-cache

%description
A macOS Tahoe-like icon theme for Linux desktops.

%package blue
Summary:        MacTahoe icon theme, blue accent
%description blue
Blue accent (the default). Ships light, dark and auto variants
and the MacTahoe cursors.

%package red
Summary:        MacTahoe icon theme, red accent
%description red
Red accent. Ships light, dark and auto variants.

%package grey
Summary:        MacTahoe icon theme, grey accent
%description grey
Grey accent. Ships light, dark and auto variants.

%prep
%autosetup -n %{dname}-%{dversion}

%build
# Prebuilt assets; nothing to compile (install.sh handles SASS).

%install
mkdir -p %{buildroot}%{_datarootdir}/icons
./install.sh --theme default --theme red --theme grey \
  --dest "%{buildroot}%{_datarootdir}/icons"
# install.sh copies COPYING into every theme dir; %%license COPYING already ships it
# once, so drop the per-theme copies (files-duplicated-waste).
find %{buildroot}%{_datarootdir}/icons -name COPYING -delete

# Upstream ships folder-code/-development/-git/... both full-color and -symbolic, but
# folder-projects has only the full-color icon. GNOME maps a folder named "Projects"
# to the icon name folder-projects, and the Files sidebar renders the SYMBOLIC icon,
# so with no folder-projects-symbolic it falls back to the full-color icon (a
# mismatched blob at 16px). Add the missing symbolic twin as a copy of
# folder-code-symbolic. install.sh copies src/places wholesale into each real theme
# dir (the -light variants symlink places to their base), so writing into every real
# places/symbolic covers all accents and variants.
for sym in $(find %{buildroot}%{_datarootdir}/icons -type d -path '*/places/symbolic'); do
  if [ -e "$sym/folder-code-symbolic.svg" ] && [ ! -e "$sym/folder-projects-symbolic.svg" ]; then
    cp "$sym/folder-code-symbolic.svg" "$sym/folder-projects-symbolic.svg"
  fi
done

%check
# Every installed theme must carry an index.theme.
n=0
for d in %{buildroot}%{_datadir}/icons/*/; do
  n=$((n+1))
  [ -f "$d/index.theme" ] || { echo "FAIL: no index.theme in $d"; exit 1; }
done
[ "$n" -gt 0 ] || { echo "FAIL: no icon themes installed"; exit 1; }
echo "index.theme gate: OK ($n themes)"
# Upstream ships no broken alias at this tag, so no patch; assert none appear.
dangling=$(find %{buildroot}%{_datadir}/icons -xtype l | wc -l)
[ "$dangling" -eq 0 ] || {
  echo "FAIL: $dangling dangling symlink(s):"
  find %{buildroot}%{_datadir}/icons -xtype l -printf '  %p -> %l\n' | head -20
  exit 1
}
echo "dangling-symlink gate: OK (0 across $n themes)"
# The folder-projects-symbolic twin we add must be present (Projects sidebar fix).
m=$(find %{buildroot}%{_datadir}/icons -path '*/places/symbolic/folder-projects-symbolic.svg' | wc -l)
[ "$m" -gt 0 ] || { echo "FAIL: folder-projects-symbolic.svg not added"; exit 1; }
echo "folder-projects-symbolic gate: OK ($m themes)"

%files
%license COPYING

%files blue
%license COPYING
%{_datarootdir}/icons/MacTahoe
%{_datarootdir}/icons/MacTahoe-light
%{_datarootdir}/icons/MacTahoe-dark

%files red
%license COPYING
%{_datarootdir}/icons/MacTahoe-red
%{_datarootdir}/icons/MacTahoe-red-light
%{_datarootdir}/icons/MacTahoe-red-dark

%files grey
%license COPYING
%{_datarootdir}/icons/MacTahoe-grey
%{_datarootdir}/icons/MacTahoe-grey-light
%{_datarootdir}/icons/MacTahoe-grey-dark

%changelog
* Sun Dec 27 2026 Hector Diaz <hdiazc@live.com> - 20260910-2
- Add folder-projects-symbolic to every theme variant (a copy of folder-code-symbolic).
  Upstream ships folder-projects only as a full-color icon with no symbolic twin, so a
  folder named "Projects" (which GNOME maps to the icon name folder-projects) renders
  as a mismatched full-color blob in the Files sidebar, which uses symbolic icons.
  %%check now asserts the twin is present; the dangling-symlink gate stays 0 (real-file
  copy, not a symlink).

* Sat Dec 12 2026 Hector Diaz <hdiazc@live.com> - 20260910-1
- Initial version of the package: upstream 2026-09-10.
- install.sh flags: --theme default --theme red --theme grey --dest. Blue is
  upstream's default accent (MacTahoe, no suffix; the folder color differs from
  upstream's separate -t blue variant, which is not packaged). The default theme
  carries the cursors; -t blue/red/grey alone would leave cursor-only
  MacTahoe/-light/-dark directories without an index.theme.
- Drop the per-theme COPYING copies install.sh creates: %%license COPYING
  already ships it once (files-duplicated-waste).
- No patch: install.sh output has 0 dangling symlinks across all 9 accents x 3
  variants (and with --bold, default and red), and every index.theme
  Directories=/ScaledDirectories= entry exists. %%check asserts the index.theme
  and zero-dangling gates.
