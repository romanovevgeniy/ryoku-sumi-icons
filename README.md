![Ryoku Sumi icon theme](docs/cover.svg)

# Ryoku Sumi

[Русская версия](README.ru.md) · [Full gallery](docs/gallery.svg) · [Icon mapping](coverage.tsv) · [Changelog](CHANGELOG.md)

A dark Linux icon theme inspired by the built-in Ryoku apps. Ivory shapes and vermilion accents keep the icons distinct on dark panels. The set includes **188 designs across 462 SVG files** for applications, folders, drives and file types.

[Browse the 80 new app icons in 1.1.0](docs/new-1.1.0.svg)

[Compare 1.1.1 and 1.2.0](docs/compare-1.2.0.svg)

## Install

Run from the extracted folder in your graphical session. Requires Bash, Python 3.9+ and GSettings with the GNOME desktop interface schema. No root privileges required.

```bash
bash install.sh check
bash install.sh
```

Already installed with the Sumi 1.x installer? Run this from the new folder instead. Both patches are included.

```bash
bash install.sh update
```

The installer copies the theme into `~/.local/share/icons/Ryoku-Sumi`, sets the GNOME icon theme and updates existing `gtk-icon-theme-name` entries in regular GTK 3 and 4 settings files. XDG paths are respected. Desktop launchers are left intact.

Restart affected apps. If your shell manages icons separately, select **Ryoku-Sumi** there. Built-in icons and absolute paths can bypass the theme. Missing icons fall back to Adwaita and hicolor.

## Restore your previous theme

```bash
bash install.sh rollback
```

Rollback returns to the state before the first install, including after an update. Backups live under `~/.local/state/ryoku-sumi`. GTK files edited since installation are left alone. Restore any manually selected shell theme separately.

For a custom ChatGPT web launcher, set `Icon=chatgpt` in its desktop entry. Browser-generated icon names can differ.

## Contributing

Include the app name, its desktop ID, the exact `Icon=` value and a screenshot. To add an icon, place the SVG under the appropriate `Ryoku-Sumi/scalable/` directory, update the app mapping if applicable and run `python3 gallery.py` followed by `bash install.sh check`.

## License

The [MIT License](LICENSE) covers the project code, documentation and original Ryoku Sumi artwork. Keep the copyright and license notice when redistributing the project or substantial portions of it.

Third-party logos and trademarks are excluded and belong to their respective owners. This project is independent of Ryoku and the applications represented here.
