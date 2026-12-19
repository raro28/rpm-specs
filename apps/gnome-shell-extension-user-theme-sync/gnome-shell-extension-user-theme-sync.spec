%global srcname user-theme-sync
%global uuid    user-theme-sync@ekthor

Name:           gnome-shell-extension-user-theme-sync
Version:        0.4.1
Release:        1%{?dist}
Summary:        GNOME Shell extension that switches themes with the light/dark color scheme
BuildArch:      noarch

License:        GPL-3.0-or-later
URL:            https://github.com/raro28/%{srcname}
Source0:        %{url}/releases/download/v%{version}/%{srcname}-%{version}.tar.gz

# Authored in TypeScript, built by CI into the release tarball; the RPM
# compiles nothing and needs no BuildRequires.

# The extension declares shell-version ["51"] and shell extensions break across
# GNOME major versions, so pin to the 51.x series.
Requires:       (gnome-shell >= 51 with gnome-shell < 52)
# Reads org.gnome.desktop.interface color-scheme and sets gtk-theme, icon-theme
# and cursor-theme there.
Requires:       gsettings-desktop-schemas
# The preferences window (gjs, outside the shell) imports Gtk 4 and Adw
# statically, and Gly/GlyGtk4 for the embedded editor's thumbnails. gnome-shell
# does not require Glycin.
Requires:       gtk4
Requires:       libadwaita
Requires:       glycin-libs
Requires:       glycin-gtk4-libs
Requires:       glycin-loaders
# The embedded wallpaper editor writes the light/dark config, which
# per-monitor-wallpaper reads from 3.0.0 on; an installed older one is refused.
Requires:       (gnome-shell-extension-per-monitor-wallpaper >= 3.0.0 if gnome-shell-extension-per-monitor-wallpaper)
# Shell theme target: sets org.gnome.shell.extensions.user-theme name.
Recommends:     gnome-shell-extension-user-theme
# Wallpaper section: the extension that paints what the editor writes.
Recommends:     gnome-shell-extension-per-monitor-wallpaper >= 3.0.0
# "Open Mural" row; hidden when not installed.
Recommends:     mural >= 2.0.0
# "Night Light Settings" button of the Dark Style Follows Night Light row; hidden
# when not installed. gsd-color (gnome-settings-daemon) is required by gnome-shell.
Recommends:     gnome-control-center

# Mural's editor modules are bundled into prefs.js (node_modules/mural, v2.2.0).
Provides:       bundled(nodejs-mural) = 2.2.0

%description
A GNOME Shell extension that follows the system color scheme
(org.gnome.desktop.interface color-scheme) and applies a separate light and
dark GTK3 theme, icon theme, cursor theme and shell theme. An optional
override applies the GTK theme's GTK 4 style sheet to GTK 4 apps, per mode, by
importing it from a style sheet in the user's configuration directory. The
shell theme is applied through
the User Themes extension. The preferences embed Mural's per-monitor wallpaper
editor for each mode.

Installed system-wide. Enable it per user with:
    gnome-extensions enable %{uuid}

%prep
%autosetup -n %{uuid}

%build
# Nothing to build.

%install
install -d %{buildroot}%{_datadir}/gnome-shell/extensions/%{uuid}
install -pm 0644 metadata.json extension.js prefs.js \
    %{buildroot}%{_datadir}/gnome-shell/extensions/%{uuid}/
# Schema goes to the global dir, where glib2's file trigger compiles it and
# Extension.getSettings() finds it (the extension ships no schemas/ directory),
# as gnome-shell-extension-user-theme does.
install -Dpm 0644 schemas/org.gnome.shell.extensions.%{srcname}.gschema.xml \
    %{buildroot}%{_datadir}/glib-2.0/schemas/org.gnome.shell.extensions.%{srcname}.gschema.xml

%files
%license LICENSE
%doc README.md
%{_datadir}/gnome-shell/extensions/%{uuid}/
%{_datadir}/glib-2.0/schemas/org.gnome.shell.extensions.%{srcname}.gschema.xml

%changelog
* Fri Dec 18 2026 Hector Diaz <hdiazc@live.com> - 0.4.1-1
- Upstream 0.4.1: bundles Mural 2.2.0

* Wed Dec 09 2026 Hector Diaz <hdiazc@live.com> - 0.4.0-1
- Upstream 0.4.0: preferences split into Style and Wallpaper pages

* Wed Dec 09 2026 Hector Diaz <hdiazc@live.com> - 0.3.1-1
- Upstream 0.3.1: bundles Mural 2.1.0 (default wallpaper row)

* Sat Nov 28 2026 Hector Diaz <hdiazc@live.com> - 0.3.0-1
- Upstream 0.3.0: libadwaita override switches live with the style

* Sat Nov 28 2026 Hector Diaz <hdiazc@live.com> - 0.2.0-1
- Upstream 0.2.0: dark style follows Night Light

* Sat Nov 28 2026 Hector Diaz <hdiazc@live.com> - 0.1.0-1
- Initial package
