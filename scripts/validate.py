#!/usr/bin/env python3
"""Validate the split glossary data (or an assembled XML file).

Errors fail the run. Dead links and duplicate titles are warnings: they are
listed for the maintainer, never deleted automatically.
"""

from __future__ import annotations

import argparse
import collections
import html
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

from common import (
    DATA_DIR,
    ENTRY_RE,
    PERSIAN_RE,
    entry_digest,
    entry_id,
    entry_title,
    read_manifest,
    split_files,
)

POS_SPAN_RE = re.compile(r'<span class="pos"[^>]*>(.*?)</span>', re.S)
EN_SPAN_RE = re.compile(r'<span class="en"[^>]*>(.*?)</span>', re.S)
SENSE_RE = re.compile(r'<p class="sense">(.*?)</p>', re.S)
INDEX_RE = re.compile(r"<d:index\b([^>]*)/>")
LINK_RE = re.compile(r'x-dictionary:d:([^"]*)')
TAG_RE = re.compile(r"<[^>]+>")
POS_TEXT_RE = re.compile(r"^[A-Za-z][A-Za-z.&/, ]*$")
FRONT_MATTER_ID = "front_back_matter"


def normalize_title(title: str) -> str:
    return re.sub(r"[\W_]+", "", title.casefold())


def well_formed(path: Path) -> str | None:
    try:
        for _, element in ET.iterparse(str(path), events=("end",)):
            element.clear()
    except ET.ParseError as error:
        return str(error)
    return None


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--file", help="validate one assembled XML file instead of data/")
    parser.add_argument("--data-dir", default=str(DATA_DIR))
    parser.add_argument("--all-dead-links", action="store_true")
    parser.add_argument("--dead-links-limit", type=int, default=50)
    parser.add_argument("--skip-manifest", action="store_true")
    args = parser.parse_args()

    if args.file:
        paths = [Path(args.file)]
        if not paths[0].exists():
            print(f"error: file not found: {paths[0]}", file=sys.stderr)
            return 1
    else:
        paths = split_files(Path(args.data_dir))
        if not paths:
            print(f"error: no split files in {args.data_dir}", file=sys.stderr)
            return 1

    errors: list[str] = []
    warnings: list[str] = []

    blocks: list[str] = []
    for path in paths:
        problem = well_formed(path)
        if problem:
            errors.append(f"{path.name}: not well-formed: {problem}")
            continue
        blocks.extend(ENTRY_RE.findall(path.read_text(encoding="utf-8")))

    ids = collections.Counter()
    titles = collections.Counter()
    title_by_id = {}
    for block in blocks:
        identifier = entry_id(block)
        title = entry_title(block)
        if not identifier:
            errors.append("entry without an id")
            continue
        if identifier in ids:
            errors.append(f"duplicate id: {identifier}")
        ids[identifier] += 1
        if not title:
            errors.append(f"empty title (id {identifier})")
            continue
        if title.startswith("@"):
            errors.append(f"title starts with @: {title!r} (id {identifier})")
        titles[title] += 1
        title_by_id[identifier] = title

    for title, count in sorted(titles.items()):
        if count > 1:
            warnings.append(f"duplicate title: {title!r} ({count} entries)")

    dead = collections.Counter()
    dead_refs = 0
    links_to_at = 0
    missing_index = []
    index_mismatch = []
    stray_pos = []
    bad_pos = []
    bad_en = []
    unbalanced = []
    no_fa = []
    h1_missing = []

    for block in blocks:
        identifier = entry_id(block) or "?"
        title = entry_title(block) or ""

        if 'class="fa"' not in block:
            no_fa.append(identifier)
        if block.count("<h1>") != 1:
            h1_missing.append(identifier)

        index = INDEX_RE.search(block)
        if identifier == FRONT_MATTER_ID:
            pass
        elif not index:
            missing_index.append(identifier)
        else:
            value = re.search(r'd:value="([^"]*)"', index.group(1))
            value = html.unescape(value.group(1)) if value else None
            if value != title:
                index_mismatch.append(f"{identifier}: index={value!r} title={title!r}")

        for target in LINK_RE.findall(block):
            target = html.unescape(target)
            if target.startswith("@"):
                links_to_at += 1
            if target not in titles:
                dead[target] += 1
                dead_refs += 1

        if ":)" in block or "(:)" in block:
            stray_pos.append(identifier)

        for match in POS_SPAN_RE.finditer(block):
            text = html.unescape(TAG_RE.sub("", match.group(1))).strip()
            if not text:
                bad_pos.append(f"{identifier}: empty .pos span")
            elif PERSIAN_RE.search(text) or not POS_TEXT_RE.match(text):
                bad_pos.append(f"{identifier}: bad .pos span {text!r}")

        for match in EN_SPAN_RE.finditer(block):
            text = TAG_RE.sub("", match.group(1)).strip()
            if not text:
                bad_en.append(f"{identifier}: empty .en span")
            elif PERSIAN_RE.search(text):
                bad_en.append(f"{identifier}: Persian inside .en {text!r}")

        for match in SENSE_RE.finditer(block):
            text = TAG_RE.sub("", match.group(1))
            if text.count("(") != text.count(")"):
                unbalanced.append(identifier)
                break

    if missing_index:
        errors.append(f"entries without <d:index>: {len(missing_index)} (e.g. {missing_index[:5]})")
    if index_mismatch:
        errors.append(f"index/title mismatches: {len(index_mismatch)} (e.g. {index_mismatch[:3]})")
    if links_to_at:
        errors.append(f"links to @ pages: {links_to_at}")
    if stray_pos:
        errors.append(f"stray ':) / (:)' near POS spans: {len(stray_pos)} entries (e.g. {stray_pos[:5]})")
    if bad_pos:
        errors.append(f"invalid .pos spans: {len(bad_pos)} (e.g. {bad_pos[:3]})")
    if bad_en:
        warnings.append(f"suspicious .en spans: {len(bad_en)} (e.g. {bad_en[:3]})")
    if no_fa:
        warnings.append(f"entries without .fa block: {len(no_fa)} (e.g. {no_fa[:5]})")
    if h1_missing:
        warnings.append(f"entries without exactly one <h1>: {len(h1_missing)} (e.g. {h1_missing[:5]})")
    if unbalanced:
        warnings.append(
            f"sense paragraphs with unbalanced parentheses: {len(unbalanced)} "
            f"(e.g. {unbalanced[:5]})"
        )

    if dead:
        warnings.append(f"dead x-dictionary:d: links: {len(dead)} targets, {dead_refs} references")
        normalized_titles = {normalize_title(title) for title in titles}
        near = sum(1 for target in dead if normalize_title(target) in normalized_titles)
        if near:
            warnings.append(f"  of those targets, {near} match a title after case/punctuation folding")

    if not args.file and not args.skip_manifest and not errors:
        manifest = read_manifest()
        if manifest is None:
            warnings.append("data/MANIFEST is missing; run scripts/assemble.py --write-manifest")
        else:
            count, digest = entry_digest(blocks)
            if (manifest["entries"], manifest["sha256"]) != (count, digest):
                errors.append("data/MANIFEST does not match the data; run scripts/assemble.py --write-manifest")

    print(f"files: {len(paths)}")
    print(f"entries: {len(blocks)}")
    print(f"errors: {len(errors)}")
    print(f"warnings: {len(warnings)}")

    if warnings:
        print("\nWARNINGS")
        for warning in warnings:
            print(f"- {warning}")

    if dead:
        print(f"\nDEAD LINK TARGETS ({len(dead)})")
        limit = 0 if args.all_dead_links else max(0, args.dead_links_limit)
        for target, count in dead.most_common(limit or None):
            print(f"{count:4d}  {target}")
        if limit and len(dead) > limit:
            print(f"... {len(dead) - limit} more (use --all-dead-links)")

    if errors:
        print("\nERRORS")
        for error in errors:
            print(f"- {error}")
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
