#!/usr/bin/env python3
"""Strip leftover ':)' and '(:)' artifacts around POS/English spans in data/.

The Babylon source stores part-of-speech groups as `:)<pos>(meanings`. The
cleaner wrapped the POS tag but left the punctuation. This is a narrow,
mechanical fix: remove `:)`/`(:)` and the opening parenthesis that belongs to
the same group. Meaning grouping is not changed.

Usage:
    python3 scripts/fix_pos.py           # report only
    python3 scripts/fix_pos.py --write   # rewrite data files
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

from common import DATA_DIR, split_files

SPAN = r'<span class="(?:pos|en)"[^>]*>[^<]*</span>'
GROUP = rf"(?:{SPAN}\s*(?:,\s*|&amp;\s*|-\s*)?)+"
ARTIFACT_RE = re.compile(rf"\s*(?:\(:\)|:\))\s*(\.?)\s*({GROUP})\s*\(")


def clean_text(text: str) -> tuple[str, int]:
    changed = 0

    def replace(match: re.Match) -> str:
        nonlocal changed
        changed += 1
        dot = match.group(1) or ""
        spans = match.group(2).rstrip()
        before = match.string[match.start() - 1] if match.start() else ""
        after = match.string[match.end() : match.end() + 1]
        lead = "" if (not before or before.isspace()) else " "
        trail = "" if (not after or after.isspace()) else " "
        prefix = (dot + " ") if dot else ""
        return lead + prefix + spans + trail

    cleaned = ARTIFACT_RE.sub(replace, text)
    cleaned = cleaned.replace(":)", "").replace("(:)", "")
    cleaned = re.sub(r'(<p class="sense">)[ \t]+', r"\1", cleaned)
    return cleaned, changed


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--data-dir", default=str(DATA_DIR))
    args = parser.parse_args()

    paths = split_files(Path(args.data_dir))
    if not paths:
        print(f"error: no split files in {args.data_dir}", file=sys.stderr)
        return 1

    changed_total = 0
    remaining = 0
    for path in paths:
        text = path.read_text(encoding="utf-8")
        cleaned, changed = clean_text(text)
        remaining += cleaned.count(":)") + cleaned.count("(:)")
        if changed:
            changed_total += changed
            print(f"{path.name}: {changed} artifact groups")
            if args.write:
                path.write_text(cleaned, encoding="utf-8")

    print(f"artifact groups: {changed_total}")
    print(f"remaining ':)' / '(:)': {remaining}")
    if remaining and not args.write:
        return 1
    if args.write and remaining:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
