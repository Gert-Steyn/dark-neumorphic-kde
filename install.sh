#!/usr/bin/env bash
# Install the Neu Dark theme for the current user.
#
#   ./install.sh           copy the theme into ~/.local/share and ~/.config/Kvantum (changes nothing visible)
#   ./install.sh --apply   also switch to it: global theme, wallpaper, and the Kvantum widget style if
#                          Kvantum is installed. Your current settings are saved first, so
#                          ./uninstall.sh --restore can switch back.
set -euo pipefail

here="$(cd "$(dirname "$0")" && pwd)"
dist="$here/dist"
data="${XDG_DATA_HOME:-$HOME/.local/share}"
conf="${XDG_CONFIG_HOME:-$HOME/.config}"
backup="$data/neudark/previous-look.conf"
apply=false
[[ "${1:-}" == "--apply" ]] && apply=true

if [[ ! -d "$dist" ]]; then
    echo "dist/ not found: run ./build.py first" >&2
    exit 1
fi

copy_dir() {  # copy_dir SRC DEST: replace DEST with SRC
    rm -rf "$2"
    mkdir -p "$(dirname "$2")"
    cp -r "$1" "$2"
    echo "  $2"
}

echo "Installing Neu Dark:"
mkdir -p "$data/color-schemes"
cp "$dist/color-schemes/NeuDark.colors" "$data/color-schemes/"
echo "  $data/color-schemes/NeuDark.colors"
copy_dir "$dist/plasma/desktoptheme/NeuDark" "$data/plasma/desktoptheme/NeuDark"
copy_dir "$dist/plasma/look-and-feel/org.neudark.desktop" "$data/plasma/look-and-feel/org.neudark.desktop"
copy_dir "$dist/aurorae/themes/NeuDark" "$data/aurorae/themes/NeuDark"
copy_dir "$dist/wallpapers/NeuDark" "$data/wallpapers/NeuDark"
copy_dir "$dist/Kvantum/NeuDark" "$conf/Kvantum/NeuDark"

# Plasma caches rendered SVGs; drop ours so a reinstall shows the new version
rm -rf "${XDG_CACHE_HOME:-$HOME/.cache}"/plasma_theme_NeuDark* "${XDG_CACHE_HOME:-$HOME/.cache}"/ksvg-elements* 2>/dev/null || true

if ! $apply; then
    echo
    echo "Installed. Pick it in System Settings > Colors & Themes > Global Theme > Neu Dark,"
    echo "or run: ./install.sh --apply"
    exit 0
fi

read_cfg() { kreadconfig6 --file "$1" --group "$2" --key "$3" 2>/dev/null || true; }

if [[ ! -f "$backup" ]]; then
    mkdir -p "$(dirname "$backup")"
    {
        echo "LookAndFeelPackage=$(read_cfg kdeglobals KDE LookAndFeelPackage)"
        echo "ColorScheme=$(read_cfg kdeglobals General ColorScheme)"
        echo "widgetStyle=$(read_cfg kdeglobals KDE widgetStyle)"
        echo "Icons=$(read_cfg kdeglobals Icons Theme)"
        echo "PlasmaTheme=$(read_cfg plasmarc Theme name)"
        echo "DecoLibrary=$(read_cfg kwinrc org.kde.kdecoration2 library)"
        echo "DecoTheme=$(read_cfg kwinrc org.kde.kdecoration2 theme)"
        echo "Splash=$(read_cfg ksplashrc KSplash Theme)"
        echo "KvantumTheme=$(read_cfg "$conf/Kvantum/kvantum.kvconfig" General theme)"
    } > "$backup"
    echo "Saved your current look to $backup"
fi

echo "Applying…"
plasma-apply-lookandfeel --apply org.neudark.desktop
# the global theme sets these too; repeat explicitly so a partial apply can't leave a mix
plasma-apply-colorscheme NeuDark >/dev/null || true
plasma-apply-desktoptheme NeuDark >/dev/null || true
kwriteconfig6 --file kwinrc --group org.kde.kdecoration2 --key library org.kde.kwin.aurorae
kwriteconfig6 --file kwinrc --group org.kde.kdecoration2 --key theme __aurorae__svg__NeuDark
plasma-apply-wallpaperimage "$data/wallpapers/NeuDark" >/dev/null 2>&1 || true

if command -v kvantummanager >/dev/null 2>&1; then
    mkdir -p "$conf/Kvantum"
    kwriteconfig6 --file "$conf/Kvantum/kvantum.kvconfig" --group General --key theme NeuDark
    kwriteconfig6 --file kdeglobals --group KDE --key widgetStyle kvantum
    echo "Widget style: Kvantum (Neu Dark). Apps pick it up when restarted."
else
    echo "Kvantum isn't installed, so apps keep the Breeze widget style in Neu Dark colours."
    echo "For the full look: sudo pacman -S kvantum && ./install.sh --apply"
fi

if command -v qdbus6 >/dev/null 2>&1; then
    qdbus6 org.kde.KWin /KWin reconfigure >/dev/null 2>&1 || true
fi
echo "Done."
