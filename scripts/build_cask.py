#!/usr/bin/env python3
"""Render the Homebrew cask for the Persian English Dictionary.

Reads version from the git tag and the zip checksum from dist/SHA256SUMS,
then writes Casks/<token>.rb into the tap directory.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "packaging" / "homebrew" / "persian-english-glossary.rb.template"
DIST = ROOT / "dist"
SUMS = DIST / "SHA256SUMS"
ZIP_NAME = "Persian-English-Dictionary.zip"
DEFAULT_URL = (
    "https://github.com/ehsania/Persian-Glossaries-for-Apple-Dictionary/"
    "releases/download/v{version}/" + ZIP_NAME
)


def version_from_git() -> str | None:
    result = subprocess.run(
        ["git", "describe", "--tags", "--abbrev=0"],
        cwd=ROOT,
        text=True,
        capture_output=True,
    )
    if result.returncode != 0:
        return None
    return result.stdout.strip().removeprefix("v")


def sha_from_sums(path: Path) -> str | None:
    for line in path.read_text(encoding="utf-8").splitlines():
        parts = line.split()
        if len(parts) == 2 and parts[1] == ZIP_NAME:
            return parts[0]
    return None


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", help="default: git tag without the leading v")
    parser.add_argument("--sha256", help="default: read from dist/SHA256SUMS")
    parser.add_argument("--url", help="default: GitHub release URL for the zip")
    parser.add_argument("--token", default="persian-english-glossary")
    parser.add_argument(
        "--tap-dir",
        default=str(ROOT.parent / "homebrew-glossaries"),
        help="tap checkout; the cask goes to <tap-dir>/Casks/<token>.rb",
    )
    parser.add_argument("--output", help="write the cask to this exact path")
    parser.add_argument("--template", default=str(TEMPLATE))
    parser.add_argument("--stdout", action="store_true", help="print instead of writing")
    args = parser.parse_args()

    version = args.version or version_from_git()
    if not version:
        print("error: no git tag found; pass --version", file=sys.stderr)
        return 1

    sha256 = args.sha256 or sha_from_sums(SUMS)
    if not sha256:
        print(f"error: {ZIP_NAME} not found in {SUMS}; run 'make dist'", file=sys.stderr)
        return 1
    if not re.fullmatch(r"[0-9a-f]{64}", sha256):
        print(f"error: invalid sha256: {sha256}", file=sys.stderr)
        return 1

    url = args.url or DEFAULT_URL.format(version=version)
    template = Path(args.template).read_text(encoding="utf-8")
    replacements = {
        "__TOKEN__": args.token,
        "__VERSION__": version,
        "__SHA256__": sha256,
        "__URL__": url,
    }
    missing = [key for key in replacements if key not in template]
    if missing:
        print(f"error: template is missing placeholders: {', '.join(missing)}", file=sys.stderr)
        return 1

    rendered = template
    for key, value in replacements.items():
        rendered = rendered.replace(key, value)

    if args.stdout:
        print(rendered, end="")
        return 0

    output = Path(args.output) if args.output else Path(args.tap_dir) / "Casks" / f"{args.token}.rb"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(rendered, encoding="utf-8")

    print(f"version: {version}")
    print(f"sha256:  {sha256}")
    print(f"url:     {url}")
    print(f"wrote:   {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
