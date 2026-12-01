#!/usr/bin/env bash
# Prepare a GitHub release. Prints the exact command and waits for confirmation.
# Never pushes, tags, or deletes anything.
set -euo pipefail

cd "$(dirname "$0")/.."

VERSION="$(git describe --tags --abbrev=0 2>/dev/null | sed 's/^v//' || true)"
if [[ -z "$VERSION" ]]; then
  echo "error: no git tag found. Create one first: git tag -a v1.0.0 -m 'v1.0.0'" >&2
  exit 1
fi

TAG="v$VERSION"
DIST="dist"
FILES=(
  "$DIST/Persian-English-Dictionary.zip"
  "$DIST/Persian-English-Dictionary.dmg"
  "$DIST/SHA256SUMS"
)

for file in "${FILES[@]}"; do
  if [[ ! -f "$file" ]]; then
    echo "error: missing $file; run 'make dist' first" >&2
    exit 1
  fi
done

if ! git ls-remote --exit-code --tags origin "refs/tags/$TAG" >/dev/null 2>&1; then
  echo "Tag $TAG is not on origin yet. Push it first, then rerun:"
  echo
  echo "  git push origin $TAG"
  exit 1
fi

NOTES="$(mktemp -t release-notes)"
trap 'rm -f "$NOTES"' EXIT

PREVIOUS="$(git describe --tags --abbrev=0 "$TAG^" 2>/dev/null || true)"
if [[ -n "$PREVIOUS" ]]; then
  RANGE="$PREVIOUS..$TAG"
else
  RANGE="$TAG"
fi

{
  echo "## $TAG"
  echo
  echo "Persian English Dictionary for macOS."
  echo
  echo "### Changes"
  echo
  git log --pretty=format:'- %s' "$RANGE"
  echo
  echo
  echo "### Files"
  echo
  echo "- \`Persian-English-Dictionary.zip\` (Homebrew cask payload)"
  echo "- \`Persian-English-Dictionary.dmg\` (manual install)"
  echo "- \`SHA256SUMS\`"
} > "$NOTES"

echo "Version: $VERSION"
echo "Tag:     $TAG"
echo
echo "Command:"
printf '  gh release create %q' "$TAG"
printf ' %q' "${FILES[@]}"
printf ' --title %q --notes-file %q --verify-tag\n' "$TAG" "$NOTES"
echo
echo "Release notes:"
sed 's/^/  /' "$NOTES"
echo
read -r -p "Create the GitHub release now? [y/N] " answer
if [[ ! "$answer" =~ ^[Yy]$ ]]; then
  echo "Aborted. Nothing was published."
  exit 0
fi

gh release create "$TAG" "${FILES[@]}" \
  --title "$TAG" \
  --notes-file "$NOTES" \
  --verify-tag
