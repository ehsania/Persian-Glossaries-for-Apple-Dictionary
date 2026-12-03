#!/usr/bin/env bash
# Apply a custom Finder icon to a .dictionary bundle.
#
# A .dictionary is treated as a folder by Finder, so CFBundleIconFile alone is
# not enough. Finder uses the classic "Icon\r" file plus the kHasCustomIcon
# Finder flag. The flag lives in an extended attribute and the icon lives in a
# resource fork, so this only works when the bundle is copied with metadata
# (ditto), which is what the DMG build does.
set -euo pipefail

BUNDLE="${1:?usage: apply_bundle_icon.sh BUNDLE ICNS}"
ICON="${2:?usage: apply_bundle_icon.sh BUNDLE ICNS}"

if [[ ! -d "$BUNDLE" ]]; then
  echo "warning: bundle not found: $BUNDLE" >&2
  exit 0
fi

mkdir -p "$BUNDLE/Contents/Resources"
cp "$ICON" "$BUNDLE/Contents/Resources/icon.icns"

if [[ -z "$(xcrun --find Rez 2>/dev/null || true)" || -z "$(xcrun --find SetFile 2>/dev/null || true)" ]]; then
  echo "warning: Rez/SetFile not found; using the generic Finder icon" >&2
  exit 0
fi

TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

cp "$ICON" "$TMP/icon.icns"
sips -i "$TMP/icon.icns" >/dev/null
xcrun DeRez -only icns "$TMP/icon.icns" > "$TMP/icon.rsrc"

ICON_FILE="$BUNDLE/Icon"$'\r'
: > "$ICON_FILE"
xcrun Rez -append "$TMP/icon.rsrc" -o "$ICON_FILE"
xcrun SetFile -a C "$BUNDLE"

# Keep the bundle plist useful for Dictionary.app and older macOS versions.
if [[ -f "$BUNDLE/Contents/Info.plist" ]]; then
  /usr/libexec/PlistBuddy -c "Add :CFBundleIconFile string icon" "$BUNDLE/Contents/Info.plist" 2>/dev/null || \
    /usr/libexec/PlistBuddy -c "Set :CFBundleIconFile icon" "$BUNDLE/Contents/Info.plist" 2>/dev/null || true
fi

touch "$BUNDLE"
echo "applied icon to $BUNDLE"
