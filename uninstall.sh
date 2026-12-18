#!/usr/bin/env bash
# Remove the Neu Dark theme.
#
#   ./uninstall.sh            remove the theme files
#   ./uninstall.sh --restore  first switch back to the look saved by `install.sh --apply`
#                             (or Breeze Dark if nothing was saved), then remove the files
set -euo pipefail

data="${XDG_DATA_HOME:-$HOME/.local/share}"
conf="${XDG_CONFIG_HOME:-$HOME/.config}"
backup="$data/neudark/previous-look.conf"

if [[ "${1:-}" == "--restore" ]]; then
    declare -A prev=()
    if [[ -f "$backup" ]]; then
        while IFS='=' read -r k v; do prev[$k]="$v"; done < "$backup"
    fi
    lnf="${prev[LookAndFeelPackage]:-org.kde.breezedark.desktop}"
    [[ "$lnf" == "org.neudark.desktop" || -z "$lnf" ]] && lnf=org.kde.breezedark.desktop
    echo "Switching back to $lnf…"
    plasma-apply-lookandfeel --apply "$lnf" || true
    # the global theme may not cover everything that was customised: restore the saved pieces
    [[ -n "${prev[ColorScheme]:-}" ]] && plasma-apply-colorscheme "${prev[ColorScheme]}" >/dev/null || true
    [[ -n "${prev[PlasmaTheme]:-}" ]] && plasma-apply-desktoptheme "${prev[PlasmaTheme]}" >/dev/null || true
    [[ -n "${prev[widgetStyle]:-}" ]] && kwriteconfig6 --file kdeglobals --group KDE --key widgetStyle "${prev[widgetStyle]}"
    [[ -z "${prev[widgetStyle]:-}" ]] && kwriteconfig6 --file kdeglobals --group KDE --key widgetStyle Breeze
    [[ -n "${prev[Icons]:-}" ]] && kwriteconfig6 --file kdeglobals --group Icons --key Theme "${prev[Icons]}"
    if [[ -n "${prev[DecoLibrary]:-}" ]]; then
        kwriteconfig6 --file kwinrc --group org.kde.kdecoration2 --key library "${prev[DecoLibrary]}"
        kwriteconfig6 --file kwinrc --group org.kde.kdecoration2 --key theme "${prev[DecoTheme]:-}"
    fi
    [[ -n "${prev[Splash]:-}" ]] && kwriteconfig6 --file ksplashrc --group KSplash --key Theme "${prev[Splash]}"
    if [[ -n "${prev[KvantumTheme]:-}" ]]; then
        kwriteconfig6 --file "$conf/Kvantum/kvantum.kvconfig" --group General --key theme "${prev[KvantumTheme]}"
    fi
    command -v qdbus6 >/dev/null 2>&1 && qdbus6 org.kde.KWin /KWin reconfigure >/dev/null 2>&1 || true
    echo "Your wallpaper isn't changed back automatically: pick one in Desktop and Wallpaper settings."
fi

current="$(kreadconfig6 --file kdeglobals --group KDE --key LookAndFeelPackage 2>/dev/null || true)"
if [[ "${1:-}" != "--restore" && "$current" == "org.neudark.desktop" ]]; then
    echo "Neu Dark is your active global theme. Run ./uninstall.sh --restore to switch back first." >&2
    exit 1
fi

echo "Removing Neu Dark files:"
for p in "$data/color-schemes/NeuDark.colors" "$data/plasma/desktoptheme/NeuDark" \
         "$data/plasma/look-and-feel/org.neudark.desktop" "$data/aurorae/themes/NeuDark" \
         "$data/wallpapers/NeuDark" "$conf/Kvantum/NeuDark" "$data/neudark"; do
    if [[ -e "$p" ]]; then rm -rf "$p"; echo "  $p"; fi
done
echo "Done."
