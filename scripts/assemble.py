#!/usr/bin/env python3
"""Assemble data/{a..z,_other}.xml into build/Persian-English-Dictionary.xml."""

from __future__ import annotations

import argparse
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

from common import (
    ASSEMBLED_XML,
    DATA_DIR,
    entry_digest,
    entry_id,
    read_blocks,
    read_manifest,
    split_files,
    write_document,
    write_manifest,
)


def check_well_formed(path: Path) -> None:
    """Parse without keeping the tree in memory."""
    for _, element in ET.iterparse(str(path), events=("end",)):
        element.clear()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", default=str(ASSEMBLED_XML))
    parser.add_argument("--data-dir", default=str(DATA_DIR))
    parser.add_argument("--write-manifest", action="store_true")
    parser.add_argument("--check-manifest", action="store_true")
    args = parser.parse_args()

    paths = split_files(Path(args.data_dir))
    if not paths:
        print(f"error: no split files in {args.data_dir}", file=sys.stderr)
        return 1

    blocks = []
    for path in paths:
        blocks.extend(read_blocks(path))

    ids = [entry_id(block) for block in blocks]
    if len(ids) != len(set(ids)):
        print("error: duplicate entry ids in data/", file=sys.stderr)
        return 1

    out = Path(args.out)
    write_document(out, blocks)
    count, digest = entry_digest(blocks)
    print(f"assembled {count} entries -> {out}")

    try:
        check_well_formed(out)
    except ET.ParseError as error:
        print(f"error: assembled XML is not well-formed: {error}", file=sys.stderr)
        return 1

    print(f"entries {count}")
    print(f"sha256 {digest}")

    if args.write_manifest:
        write_manifest(count, digest)
        print("wrote data/MANIFEST")

    if args.check_manifest:
        manifest = read_manifest()
        if manifest is None:
            print("error: data/MANIFEST is missing", file=sys.stderr)
            return 1
        if (manifest["entries"], manifest["sha256"]) != (count, digest):
            print(
                "error: data/MANIFEST does not match the data; "
                "run scripts/assemble.py --write-manifest",
                file=sys.stderr,
            )
            return 1
        print("MANIFEST matches")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
