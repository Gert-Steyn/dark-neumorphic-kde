# Dark Neumorphic KDE (Neu Dark)

Neu Dark is a dark neumorphic theme for KDE Plasma 6.

![The Neu Dark desktop: panel, window, pop-up and desktop widget](screenshots/desktop.png)

## Description

All surfaces have the same charcoal color (`#292c31`).
Soft shadows make some surfaces look raised and other surfaces look pressed in.
The light comes from the top.

A gradient (pink, violet and blue) shows only the important items:

- The active window in the task manager.
- The selected item in a list.
- A switch that is on.
- The filled part of a slider or a progress bar.
- The default button in a dialog.
- The close button of a window, when the pointer is on it.

## Screenshots

The panel and a pop-up, at 200% scale:

![The panel and the audio volume pop-up](screenshots/panel-and-popup.png)

An application with the Kvantum style:

![A settings window with buttons, text fields, sliders, check boxes and tabs](screenshots/applications.png)

## Contents

| Part | Function | Location after installation |
|---|---|---|
| Color scheme | Sets the colors of all KDE applications and of the Plasma text. | `~/.local/share/color-schemes/` |
| Plasma theme | Sets the panel, the pop-ups, the tooltips, the desktop widgets and the Plasma controls. | `~/.local/share/plasma/desktoptheme/` |
| Window decoration | Sets the title bars. The buttons are small raised discs. | `~/.local/share/aurorae/themes/` |
| Kvantum style | Sets the buttons, text fields, tabs, menus and lists in applications. | `~/.config/Kvantum/` |
| Global theme | Applies all the parts together. It also has a splash screen. | `~/.local/share/plasma/look-and-feel/` |
| Wallpaper | Charcoal, with a soft gradient light in one corner. | `~/.local/share/wallpapers/` |

Note: The Plasma theme does not draw some items, for example arrows and clocks.
For these items, Plasma uses the Breeze theme with the Neu Dark colors.

## Requirements

- KDE Plasma 6.
- Kvantum (optional). Kvantum gives the full look to applications.
- Python 3 with numpy and Pillow (only if you change the theme).
- PySide6 (only for the preview tools).

## Install the theme

1. Get the files:

   ```bash
   git clone https://github.com/Gert-Steyn/dark-neumorphic-kde.git
   ```

2. Go into the folder:

   ```bash
   cd dark-neumorphic-kde
   ```

3. Copy the theme files into your home folder:

   ```bash
   ./install.sh
   ```

   This step does not change the look of your desktop.

4. Apply the theme. Do one of these two steps:

   - Open **System Settings > Colors & Themes > Global Theme** and select **Neu Dark**.
   - Run this command:

     ```bash
     ./install.sh --apply
     ```

Note: Before `--apply` changes the settings, it keeps a copy of your current settings.
The copy is in `~/.local/share/neudark/previous-look.conf`.

## Install Kvantum (optional)

Without Kvantum, applications use the Neu Dark colors with the Breeze shapes.
With Kvantum, applications also get the raised buttons and the pressed-in text fields.

1. Install Kvantum. On Arch Linux and CachyOS, run this command:

   ```bash
   sudo pacman -S kvantum
   ```

2. Apply the theme again:

   ```bash
   ./install.sh --apply
   ```

3. Close your applications and start them again.

## Install the font (optional)

The design uses the Montserrat font.

1. Install Montserrat. On Arch Linux, the package is `ttf-montserrat` (AUR).
2. Open **System Settings > Text & Fonts**.
3. Select Montserrat.

## Limits

- Applications that do not use Qt (for example Chrome) do not use the Kvantum style.
- Chrome draws its own title bar. To get the Neu Dark title bar, open the Chrome appearance settings.
  Then set **Use system title bar and borders** to on.

## Remove the theme

1. Run this command:

   ```bash
   ./uninstall.sh --restore
   ```

   The script applies your previous settings again. Then it removes the theme files.
   If there is no copy of your previous settings, the script applies Breeze Dark.

2. Select a wallpaper in the desktop settings. The script does not change the wallpaper.

Note: Without `--restore`, the script only removes the files.
The script stops if Neu Dark is your active global theme.

## Change the theme

The `build.py` script makes all the theme files in the `dist/` folder.
These files have the values that you can change:

| File | Values |
|---|---|
| `neu/tokens.py` | The colors. |
| `neu/svg.py` | The raised surface, the pressed-in surface and the shadows. |
| `neu/plasma.py` | The sizes of the Plasma parts: corner radius, margins and shadow strength. |
| `neu/aurorae.py` | The sizes of the title bar and its buttons. |
| `neu/kvantum.py` | The sizes and the settings of the Kvantum style. |

To change the theme, do these steps:

1. Edit the values in the files.
2. Make the theme files again:

   ```bash
   ./build.py
   ```

3. Make a preview of the desktop:

   ```bash
   tools/preview.sh desktop
   ```

   The script writes `preview/desktop.png`.
   It uses a temporary configuration, thus your desktop does not change.

4. Install the new files:

   ```bash
   ./install.sh
   ```

5. If Plasma continues to show the old theme, apply a different Plasma theme. Then apply Neu Dark again.

### Preview tools

| Command | Result |
|---|---|
| `tools/preview.sh desktop` | A full desktop with the Plasma theme and the window decoration. |
| `tools/preview.sh components` | All the Plasma controls in their different conditions. |
| `tools/apps.py` | An application window with the real Kvantum engine (Kvantum is necessary). |
| `tools/kvsheet.py` | All the parts of the Kvantum style on one sheet. |

Each tool accepts a file name and a scale, for example `tools/preview.sh desktop out.png 2`.

## How the theme is made

KDE themes cut each surface into nine parts: four corners, four edges and a center.
The edges and the center stretch to fit the size of the item.

The `neu/svg.py` file draws each surface one time and cuts it into these nine parts.
The shapes are vector polygons, thus the edges stay sharp at all scales.
The shadows are blurred images at three times the size, in the SVG files.
Each shadow has a hole below its surface, because Plasma sometimes draws the shadow above the surface.

## License

Copyright (C) 2026 Gert Steyn.

The code, the theme files and the documentation have the GNU General Public License, version 2 or a later version (`GPL-2.0-or-later`).
You can share and change them under the terms of that license.
The full text is in [LICENSE](LICENSE).

The wallpaper, the screenshots and the global theme preview images have the Creative Commons Attribution-ShareAlike 4.0 license (`CC-BY-SA-4.0`).
The full text is in [LICENSES/CC-BY-SA-4.0.txt](LICENSES/CC-BY-SA-4.0.txt).

The [REUSE.toml](REUSE.toml) file shows the license of each file.

This software has no warranty. For more information, read the GPL.
