# Upstream still clamps GNOME shells >= 48 to the widgets-48-0 stylesheet
# (libs/lib-core.sh; no native GNOME 49/50 sheet), so the downstream GNOME 50
# login / notification patches below remain necessary.
Name:           mactahoe-gtk-theme
Version:        20260910
Release:        2%{?dist}
Summary:        Theme for GNOME/GTK based desktop environments
BuildArch:      noarch

# COPYING is MIT (Copyright (c) 2021 WhiteSur Developers). The installed metacity-1
# themes declare <copyright>GPL-3.0+</copyright> and the compiled gnome-shell.css
# carries the Red Hat LGPL-2.1 header (src/sass/gnome-shell/_common.scss). No other
# license notices in the installed payload: the CC-BY-SA cinnamon assets are stripped
# and the remaining SVGs only carry Inkscape's cc: namespace declaration.
License:        MIT AND GPL-3.0-or-later AND LGPL-2.1-only

%define dname MacTahoe-gtk-theme
%define dversion 2026-09-10
URL:            https://github.com/vinceliuice/%{dname}
Source0:        https://github.com/vinceliuice/%{dname}/archive/refs/tags/%{dversion}.tar.gz#/%{dname}-%{dversion}.tar.gz
# Downstream GNOME 50 styling, split into the uniform two-patch model shared with
# the other vinceliuice themes. Patch0 (selectors) carries theme-native node
# coverage: .a11y-button gains MacTahoe's login system-button look, and the
# notification .message-list-clear-button is styled alongside .dnd-button. Patch1
# (appearance) carries GNOME-native geometry: the .login-dialog-bottom-button-group
# 32px/16px spacing and the .message-list-clear-button pill radius. Additive only —
# these selectors don't exist pre-50, so the rules are inert on older shells.
Patch0:         gnome50-selectors.patch
Patch1:         gnome50-appearance.patch
Patch2:         fix-fsf-address.patch
# St rejects the upstream activities-logo "background-position: center center"
# (warning "Ignoring length property that isn't a number" on every theme load) and
# paints the image centered. Delete the declaration; a numeric "0 0" would pin the
# logo to the top-left of the button.
Patch3:         fix-shell-bg-position.patch

BuildRequires:  glib2-devel
BuildRequires:  gnome-shell
BuildRequires:  sassc
BuildRequires:  sudo
# %%check: validate the compiled GTK4 CSS with the real GTK engine
BuildRequires:  gtk4
BuildRequires:  python3-gobject-base

%description
A macOS Tahoe like theme for Linux GTK Desktops
This package ships the license only; install a color package for the theme.

%package blue
Summary:        MacTahoe GTK theme, blue accent
%description blue
Blue accent, translucent panel. Ships light and dark variants.

%package blue-solid
Summary:        MacTahoe GTK theme, blue accent, opaque
%description blue-solid
Blue accent, opaque panel. Ships light and dark variants.

%package red
Summary:        MacTahoe GTK theme, red accent
%description red
Red accent, translucent panel. Ships light and dark variants.

%package red-solid
Summary:        MacTahoe GTK theme, red accent, opaque
%description red-solid
Red accent, opaque panel. Ships light and dark variants.

%package grey
Summary:        MacTahoe GTK theme, grey accent
%description grey
Grey accent, translucent panel. Ships light and dark variants.

%package grey-solid
Summary:        MacTahoe GTK theme, grey accent, opaque
%description grey-solid
Grey accent, opaque panel. Ships light and dark variants.

%prep
%autosetup -p1 -n %{dname}-%{dversion}

%build
# Prebuilt assets; nothing to compile (install.sh handles SASS).

%install
mkdir -p %{buildroot}%{_datarootdir}/themes
# Upstream's default accent is -t default (no suffix); blue is spelled explicitly.
# -l omitted: it installs into $HOME/.config/gtk-4.0 (outside the buildroot).
# install.sh also copies gnome-theme-switcher into $HOME/.local (non-root builds; mock is non-root).
./install.sh -d %{buildroot}%{_datarootdir}/themes \
  -t blue -t red -t grey --shell -i gnome
rm -rf %{buildroot}%{_datarootdir}/themes/*-hdpi
rm -rf %{buildroot}%{_datarootdir}/themes/*-xhdpi
find %{buildroot}%{_datarootdir}/themes -maxdepth 2 -type d \
  \( -name cinnamon -o -name xfwm4 -o -name plank -o -name unity -o -name labwc \) \
  -exec rm -rf {} +
# install.sh never drops a COPYING/LICENSE copy into theme dirs (verified: no
# COPYING reference in install.sh or libs/), so there is no in-tree duplicate to strip.

%check
# GTK 4.x build-time test: parse every installed gtk-4.0 stylesheet through the
# real GTK CSS engine (GtkCssProvider) and fail on any genuine syntax error. The
# benign base-resource @import ("resource:///org/gnome/theme/...") is ignored: it
# only resolves at runtime inside a GTK application, not when linting standalone.
python3 - <<'PYEOF'
import gi, sys, glob
gi.require_version("Gtk", "4.0")
from gi.repository import Gtk
real = 0
cur = ""
def on_err(prov, section, err):
    global real
    if "does not exist" in err.message:
        return
    loc = section.get_start_location()
    sys.stderr.write("CSS ERROR " + cur + ":" + str(loc.lines + 1) + ": " + err.message + "\n")
    real += 1
files = sorted(glob.glob("%{buildroot}%{_datadir}/themes/*/gtk-4.0/*.css"))
assert files, "no gtk-4.0 css found to validate"
for cur in files:
    prov = Gtk.CssProvider()
    prov.connect("parsing-error", on_err)
    prov.load_from_path(cur)
print("GTK4 CSS parse check: " + str(len(files)) + " file(s), " + str(real) + " real error(s)")
sys.exit(1 if real else 0)
PYEOF
# Shell node-gate: the GNOME 50 selectors must have compiled into gnome-shell.css
for css in %{buildroot}%{_datadir}/themes/*/gnome-shell/gnome-shell.css; do
  grep -q 'a11y-button' "$css" || { echo "node-gate FAIL: .a11y-button missing in $css"; exit 1; }
  grep -q 'message-list-clear-button' "$css" || { echo "node-gate FAIL: .message-list-clear-button missing in $css"; exit 1; }
done
echo "shell node-gate: OK"
for d in cinnamon xfwm4 plank unity labwc; do
  found=$(find %{buildroot}%{_datadir}/themes -maxdepth 2 -type d -name "$d" | wc -l)
  [ "$found" -eq 0 ] || { echo "strip FAIL: $found $d dirs remain"; exit 1; }
done
echo "strip gate: OK"
hdpi=$(find %{buildroot}%{_datadir}/themes -maxdepth 1 -type d \
  \( -name '*-hdpi' -o -name '*-xhdpi' \) | wc -l)
[ "$hdpi" -eq 0 ] || { echo "dpi gate FAIL: $hdpi hdpi dir(s) remain"; exit 1; }
echo "dpi gate: OK"

%files
%license COPYING

%files blue
%license COPYING
%{_datarootdir}/themes/MacTahoe-Light-blue
%{_datarootdir}/themes/MacTahoe-Dark-blue

%files blue-solid
%license COPYING
%{_datarootdir}/themes/MacTahoe-Light-solid-blue
%{_datarootdir}/themes/MacTahoe-Dark-solid-blue

%files red
%license COPYING
%{_datarootdir}/themes/MacTahoe-Light-red
%{_datarootdir}/themes/MacTahoe-Dark-red

%files red-solid
%license COPYING
%{_datarootdir}/themes/MacTahoe-Light-solid-red
%{_datarootdir}/themes/MacTahoe-Dark-solid-red

%files grey
%license COPYING
%{_datarootdir}/themes/MacTahoe-Light-grey
%{_datarootdir}/themes/MacTahoe-Dark-grey

%files grey-solid
%license COPYING
%{_datarootdir}/themes/MacTahoe-Light-solid-grey
%{_datarootdir}/themes/MacTahoe-Dark-solid-grey

%changelog
* Sat Dec 12 2026 Hector Diaz <hdiazc@live.com> - 20260910-2
- fix-shell-bg-position: `background-position: 0 0` pinned the activities logo
  to the top-left of the button (%%apple_activites). Drop the declaration:
  St rejects the upstream keyword form (warning) and paints the logo centered,
  so the logo is centered again and the warning stays silenced.

* Sat Dec 12 2026 Hector Diaz <hdiazc@live.com> - 20260910-1
- Initial package, upstream tag 2026-09-10. Split into color/opacity packages
  (blue, red, grey x normal, solid); install.sh offers more axes (8 accents,
  alt window buttons, nord scheme, HD size), not shipped. Strip
  cinnamon/xfwm4/plank/unity/labwc and -hdpi/-xhdpi; keep gtk-2.0 and metacity-1.
- Patches (same set as whitesur-gtk-theme, regenerated against this source), each
  still necessary: upstream clamps shells >= 48 to widgets-48-0 (lib-core.sh), so
  .a11y-button, .login-dialog-bottom-button-group and the .message-list-clear-button
  rule (only a commented-out stub upstream) are absent (Patch0/Patch1); the FSF
  postal address in gnome-shell _common.scss is the old form (Patch2); %%apple_activites
  uses the keyword background-position (Patch3). Additive, inert on older shells.
- License: MIT AND GPL-3.0-or-later AND LGPL-2.1-only. COPYING is MIT; the installed
  metacity-1/*.xml declare <copyright>GPL-3.0+</copyright>; the compiled
  gnome-shell.css carries the Red Hat LGPL-2.1 header.
- %%check: GTK4 CSS parse through GtkCssProvider, shell node-gate, strip and dpi gates.
