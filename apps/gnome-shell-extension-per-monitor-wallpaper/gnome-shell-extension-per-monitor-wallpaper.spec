%global srcname per-monitor-wallpaper
%global uuid    per-monitor-wallpaper@ekthor

Name:           gnome-shell-extension-per-monitor-wallpaper
Version:        3.1.2
Release:        1%{?dist}
Summary:        GNOME Shell extension that paints each monitor its own wallpaper
BuildArch:      noarch

License:        GPL-3.0-or-later
URL:            https://github.com/raro28/%{srcname}
Source0:        %{url}/releases/download/v%{version}/per-monitor-wallpaper-%{version}.tar.gz

# Authored in TypeScript, built by CI into the release tarball; the RPM
# compiles nothing and needs no BuildRequires.

# The extension declares shell-version ["51"] and shell extensions break across
# GNOME major versions, so pin to the 51.x series.
Requires:       (gnome-shell >= 51 with gnome-shell < 52)
# Reads the org.gnome.desktop.background and org.gnome.desktop.interface schemas.
Requires:       gsettings-desktop-schemas

%description
A minimal GNOME Shell extension that paints each monitor its own wallpaper, read
from ~/.config/per-monitor-wallpaper/config.json, with separate light and dark
style blocks. It works where GNOME's spanned wallpaper cannot tile
(mixed-resolution / rotated monitors); any tool, or you by hand, can write the
config.

Installed system-wide. Enable it per user with:
    gnome-extensions enable %{uuid}

%prep
%autosetup -n %{uuid}

%build
# Nothing to build.

%install
install -d %{buildroot}%{_datadir}/gnome-shell/extensions/%{uuid}
install -pm 0644 metadata.json extension.js \
    %{buildroot}%{_datadir}/gnome-shell/extensions/%{uuid}/

%files
%license LICENSE
%doc README.md
%{_datadir}/gnome-shell/extensions/%{uuid}/

%changelog
* Fri Dec 11 2026 Hector Diaz <hdiazc@live.com> - 3.1.2-1
- Upstream 3.1.2: a _createBackground wrapper left on the prototype by out-of-order patch
  restores now ejects itself on its next call instead of lingering as an inactive pass-through

* Fri Dec 11 2026 Hector Diaz <hdiazc@live.com> - 3.1.1-1
- Upstream 3.1.1: re-wrap WorkspaceBackground/UnlockDialog _createBackground when another
  extension's InjectionManager restore drops our wrapper; detected and re-wrapped at the
  next repaint (workspace-switch and lock-screen backgrounds otherwise stay GNOME's)

* Sun Nov 29 2026 Hector Diaz <hdiazc@live.com> - 3.1.0-1
- Upstream 3.1.0: per-monitor wallpapers during workspace switches and on the lock screen

* Sat Nov 28 2026 Hector Diaz <hdiazc@live.com> - 3.0.0-1
- Upstream 3.0.0: config split into "light" and "dark" blocks, painted per
  org.gnome.desktop.interface color-scheme; switching style repaints. The flat
  1.x/2.x config is still read and applies to both styles.

* Fri Nov 20 2026 Hector Diaz <hdiazc@live.com> - 2.3.1-1
- Cache decoded textures: the GNOME 51 port decoded the wallpaper synchronously and
  uncached on every overview show (monitors x workspaces), stalling the overview for
  seconds. Reuse one CoglTexture per file.

* Mon Nov 16 2026 Hector Diaz <hdiazc@live.com> - 2.3.0-1
- Upstream 2.3.0: port to GNOME Shell 51. GNOME 51 removed Meta.Background.set_file;
  backgrounds are now built from a Glycin-decoded texture via set_texture.
- Requires gnome-shell 51 (drops 50); shell-version pinned to 51.

* Thu Jul 09 2026 Hector Diaz <hdiazc@live.com> - 2.2.1-1
- Paint per-monitor wallpapers when the session opens in the overview; a system-wide
  install enabled after the overview was shown, leaving GNOME's single wallpaper on
  every monitor until the overview was dismissed

* Sat Jun 27 2026 Hector Diaz <hdiazc@live.com> - 2.2.0-1
- Remove the bundled preferences UI; the editing GUI is now the standalone mural app. Reader-only extension.

* Mon Jun 22 2026 Hector Diaz <hdiazc@live.com> - 2.1.0-1
- Add preferences UI (per-monitor wallpaper + fit-mode preview); honor the config "mode" field

* Sun Jun 21 2026 Hector Diaz <hdiazc@live.com> - 2.0.0-1
- Port to TypeScript/esbuild; Source0 is now the CI-built release tarball (no behavior change)

* Sun Jun 21 2026 Hector Diaz <hdiazc@live.com> - 1.0.2-1
- Fix secondary monitors going unpainted (windows smear): assert the
  background actor is visible whenever the extension paints it

* Thu Jun 18 2026 Hector Diaz <hdiazc@live.com> - 1.0.1-1
- Correct README config example: drop the unused per-monitor "mode" key and a
  nonexistent monitor-listing command

* Thu Jun 18 2026 Hector Diaz <hdiazc@live.com> - 1.0.0-1
- Initial package
