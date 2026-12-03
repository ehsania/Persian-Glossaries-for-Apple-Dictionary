#!/usr/bin/env python3
"""Split the cleaned monolith into data/{a..z,_other}.xml.

This is a one-time migration helper. Each output file is a complete
<d:dictionary> document with one entry per block, ordered by
(casefolded title, title, id).
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from common import (
    DATA_DIR,
    ENTRY_RE,
    SPLIT_NAMES,
    entry_digest,
    entry_id,
    entry_title,
    read_blocks,
    write_document,
)


def group_for(title: str) -> str:
    initial = title[0].casefold() if title else ""
    return initial if "a" <= initial <= "z" else "_other"


def sort_key(block: str):
    title = entry_title(block) or ""
    return (title.casefold(), title, entry_id(block) or "")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "source",
        nargs="?",
        default=str(DATA_DIR / "Persian-English-Dictionary.xml"),
        help="cleaned monolith (default: data/Persian-English-Dictionary.xml)",
    )
    parser.add_argument("--out-dir", default=str(DATA_DIR))
    parser.add_argument("--check", action="store_true", help="compare existing split files")
    args = parser.parse_args()

    source = Path(args.source)
    if not source.exists():
        print(f"error: source not found: {source}", file=sys.stderr)
        return 1

    blocks = ENTRY_RE.findall(source.read_text(encoding="utf-8"))
    source_count, source_digest = entry_digest(blocks)
    print(f"source: {source_count} entries, sha256 {source_digest}")

    blocks.sort(key=sort_key)
    groups = {name: [] for name in SPLIT_NAMES}
    for block in blocks:
        groups[group_for(entry_title(block) or "")].append(block)

    out_dir = Path(args.out_dir)
    written = []
    for name in SPLIT_NAMES:
        path = out_dir / f"{name}.xml"
        expected = groups[name]
        if args.check:
            if not path.exists():
                print(f"MISSING {path}")
                return 1
            actual = read_blocks(path)
            if [entry_id(b) for b in actual] != [entry_id(b) for b in expected]:
                print(f"DIFF {path}")
                return 1
        else:
            write_document(path, expected)
            print(f"{path.name}: {len(expected)}")
        written.extend(expected)

    count, digest = entry_digest(written)
    print(f"split:  {count} entries, sha256 {digest}")
    if (count, digest) != (source_count, source_digest):
        print("MISMATCH: split is not semantically identical to the source", file=sys.stderr)
        return 1
    print("MATCH: split is semantically identical to the source")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
