#!/usr/bin/env bash
# Render a preview scene against ./dist in a throwaway KDE config, so your own desktop is untouched.
#   tools/preview.sh [components|desktop] [out.png] [scale]
set -euo pipefail
here="$(cd "$(dirname "$0")/.." && pwd)"
scene="${1:-components}"
case "$scene" in
    components) qml_src="$here/tools/preview.qml" ;;
    desktop) qml_src="$here/tools/desktop.qml" ;;
    *.qml) qml_src="$scene" ;;
    *) [[ "$scene" == *.qml ]] && qml_src="$scene" || { echo "unknown scene: $scene" >&2; exit 1; } ;;
esac
out="${2:-$here/preview/$scene.png}"
scale="${3:-1}"
mkdir -p "$(dirname "$out")"
sandbox="$(mktemp -d)"
trap 'rm -rf "$sandbox"' EXIT
mkdir -p "$sandbox/config" "$sandbox/cache" "$sandbox/data"
ln -s "$here/dist/plasma" "$sandbox/data/plasma"
ln -s "$here/dist/color-schemes" "$sandbox/data/color-schemes"
printf '[Theme]\nname=NeuDark\n' > "$sandbox/config/plasmarc"
# kdeglobals = the colour scheme (that is what applying a scheme does)
cp "$here/dist/color-schemes/NeuDark.colors" "$sandbox/config/kdeglobals"
printf '\n[Icons]\nTheme=breeze-dark\n' >> "$sandbox/config/kdeglobals"
rc="$here/dist/aurorae/themes/NeuDark/NeuDarkrc"
get() { sed -n "s/^$1=//p" "$rc"; }
sed -e "s/PADT/$(get PaddingTop)/;s/PADR/$(get PaddingRight)/;s/PADB/$(get PaddingBottom)/;s/PADL/$(get PaddingLeft)/" \
    "$qml_src" > "$sandbox/scene.qml"
XDG_CONFIG_HOME="$sandbox/config" XDG_CACHE_HOME="$sandbox/cache" \
XDG_DATA_HOME="$sandbox/data" XDG_DATA_DIRS="$sandbox/data:/usr/local/share:/usr/share" \
QT_QPA_PLATFORM=offscreen QT_SCALE_FACTOR="$scale" QT_QUICK_CONTROLS_STYLE=org.kde.desktop \
    qml6 "$sandbox/scene.qml" -- "$here/dist" "$out" 2>&1 | grep -vE 'propagateSizeHints|^$' || true
echo "wrote $out"
