Name:           phinger-cursor-theme
Version:        2.2
Release:        1%{?dist}
Summary:        Phinger cursor theme, light, dark and left-handed variants
BuildArch:      noarch

# Upstream README: "All assets ... are licensed under the CC-BY-SA-4.0 License"; GitHub
# reports CC-BY-SA-4.0 and LICENSE at the v2.2 tag is the CC BY-SA 4.0 legal code. The
# release tarball carries no license file (Source1) and the SVGs carry no license metadata.
License:        CC-BY-SA-4.0
URL:            https://github.com/phisch/phinger-cursors
# Prebuilt assets, upstream's documented install route (README "Manually"); the
# builder is phisch/cursor-theme-builder, fed from a Figma document, so there is
# no source build. Source0 is renamed because the asset name carries no version;
# Source1 because LICENSE would collide in the flat SOURCES/.
Source0:        %{url}/releases/download/v%{version}/phinger-cursors-variants.tar.bz2#/phinger-cursors-variants-%{version}.tar.bz2
Source1:        https://raw.githubusercontent.com/phisch/phinger-cursors/v%{version}/LICENSE#/phinger-cursors-LICENSE-%{version}

# %%check: python3 parses the metadata.json files.
BuildRequires:  python3

%description
Phinger Cursors, a cursor theme designed in Figma. Ships the light and dark
variants, each with a left-handed counterpart, as Xcursor files and as scalable
SVG cursors (cursors_scalable, read by GNOME Shell 51).

%prep
%setup -q -c -n %{name}-%{version}
cp -p %{SOURCE1} LICENSE

%build
# Prebuilt assets; nothing to compile.

%install
mkdir -p %{buildroot}%{_datadir}/icons
cp -a phinger-cursors-* %{buildroot}%{_datadir}/icons/

%check
icons=%{buildroot}%{_datadir}/icons
n=0
for d in "$icons"/phinger-cursors-*/; do
  n=$((n+1))
  [ -f "$d/index.theme" ] || { echo "FAIL: no index.theme in $d"; exit 1; }
done
[ "$n" -eq 4 ] || { echo "FAIL: expected 4 themes, found $n"; exit 1; }
echo "index.theme gate: OK ($n themes)"
# Xcursor: core names present (a -left theme inherits the rest from its Inherits=
# theme) and every regular file carries the Xcur magic.
for d in "$icons"/phinger-cursors-*/; do
  parent=$(sed -n 's/^Inherits=//p' "$d/index.theme")
  for c in left_ptr default text pointer hand2 wait watch; do
    [ -e "$d/cursors/$c" ] || [ -e "$icons/$parent/cursors/$c" ] || \
      { echo "FAIL: no Xcursor $c in $d"; exit 1; }
  done
  for f in "$d"/cursors/*; do
    [ -L "$f" ] || [ "$(head -c4 "$f")" = Xcur ] || { echo "FAIL: not Xcursor: $f"; exit 1; }
  done
done
echo "Xcursor gate: OK"
# SVG: every theme ships cursors_scalable, each metadata.json parses and names
# existing SVGs, and the cursor-shape names GNOME 51 asks for resolve.
for d in "$icons"/phinger-cursors-*/; do
  m=0
  for j in "$d"/cursors_scalable/*/metadata.json; do
    m=$((m+1))
    python3 -I -m json.tool "$j" >/dev/null || { echo "FAIL: bad JSON: $j"; exit 1; }
    grep -q '"filename"' "$j" || { echo "FAIL: no filename in $j"; exit 1; }
    for s in $(grep -o '"filename": *"[^"]*"' "$j" | cut -d'"' -f4); do
      [ -f "$(dirname "$j")/$s" ] || { echo "FAIL: $j names missing $s"; exit 1; }
    done
  done
  [ "$m" -gt 0 ] || { echo "FAIL: no cursors_scalable metadata in $d"; exit 1; }
  for c in left_ptr default text pointer wait progress dnd-ask all-resize; do
    [ -f "$d/cursors_scalable/$c/metadata.json" ] || { echo "FAIL: no scalable $c in $d"; exit 1; }
  done
done
echo "cursors_scalable gate: OK"
dangling=$(find "$icons" -xtype l | wc -l)
[ "$dangling" -eq 0 ] || {
  echo "FAIL: $dangling dangling symlink(s):"
  find "$icons" -xtype l -printf '  %p -> %l\n' | head -20
  exit 1
}
echo "dangling-symlink gate: OK (0 across $n themes)"

%files
%license LICENSE
%{_datadir}/icons/phinger-cursors-light
%{_datadir}/icons/phinger-cursors-light-left
%{_datadir}/icons/phinger-cursors-dark
%{_datadir}/icons/phinger-cursors-dark-left

%changelog
* Sat Dec 12 2026 Hector Diaz <hdiazc@live.com> - 2.2-1
- Initial version of the package: upstream v2.2.
- Source0 is upstream's prebuilt phinger-cursors-variants.tar.bz2 (documented
  install route): 4 themes (light, dark, light-left, dark-left), Xcursor plus
  cursors_scalable SVG. Source1 is LICENSE at the v2.2 tag (CC-BY-SA-4.0); the
  tarball has none.
- %%check asserts index.theme, Xcursor core names and magic, cursors_scalable
  metadata.json validity and referenced SVGs, and zero dangling symlinks.
