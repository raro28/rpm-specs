# vinceliuice GTK themes (colloid/fluent/mactahoe/orchis/qogir/whitesur)

Downstream GNOME 50 coverage, `%check` and ground-truth sources for the six vinceliuice GTK
theme specs under `themes/`.

- install.sh clamps GNOME shells ≥48 to the 48-era stylesheet
  (`shell-48-0`/`widgets-48-0`), leaving GNOME 50 nodes unstyled; downstream
  patches add coverage ([building.md](building.md) → "vinceliuice GTK themes").
- Each carries a `%check` (`BuildRequires: gtk4 python3-gobject-base`): parses
  compiled `gtk-4.0` CSS via `GtkCssProvider` (headless in mock) and greps the
  GNOME 50 selectors in `gnome-shell.css`.
- GNOME 50 ground truth (from this host): shell nodes from
  `/usr/share/gnome-shell/gnome-shell-theme.gresource`; libadwaita CSS from
  `/usr/lib64/libadwaita-1.so.0` (both via `gresource extract`).
