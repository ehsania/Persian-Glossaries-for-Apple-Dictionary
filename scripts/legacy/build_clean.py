#!/usr/bin/env python3
import re
import sys
from collections import defaultdict

src, dst = sys.argv[1], sys.argv[2]
text = open(src, encoding="utf-8").read()

ANCHOR_ANY = re.compile(r"<a\s([^>]*)>(.*?)</a>", re.S)
GOOD_ATTRS = re.compile(r'^\s*href="[^"]*"\s*$')
ANCHOR = re.compile(r'<a href="x-dictionary:d:([^"]*)">(.*?)</a>', re.S)
ENTRY = re.compile(r"<d:entry\b[^>]*>.*?</d:entry>", re.S)
OPEN = re.compile(r"<d:entry\b([^>]*)>")
INDEX = re.compile(r"<d:index\b[^>]*/>")
H1 = re.compile(r"<h1>.*?</h1>", re.S)
BODY = re.compile(r'<div dir="rtl">(.*)</div>', re.S)


def attr(attrs, name):
    m = re.search(r"(?<![\w:])" + re.escape(name) + r'="([^"]*)"', attrs)
    return m.group(1) if m else None


def norm(s):
    # case/punctuation/space-insensitive key: "air-brake" == "air brake"
    return re.sub(r"[\W_]+", "", s.casefold())


POS = {
    "n",
    "v",
    "vt",
    "vi",
    "adj",
    "adv",
    "prep",
    "conj",
    "pron",
    "int",
    "interj",
    "num",
    "art",
    "aux",
    "pl",
    "abbr",
    "det",
}
WORD = r"[A-Za-z]+(?:(?:&amp;|&apos;|[.\-/'])[A-Za-z]+)*\.?"
LATIN = re.compile(
    r"(?P<pre>[\s:()]*)(?<![&#A-Za-z0-9])"
    r"(?P<run>" + WORD + r"(?: " + WORD + r")*)"
    r"(?P<post>[\s:()]*)"
)


def _tag(m):
    run = m.group("run")
    toks = [t.lower() for t in re.split(r"&amp;|&apos;|[.\-/' ]", run) if t]
    if toks and all(t in POS for t in toks):
        # POS tag: drop the scrambled ( ) : around it, show as a small label
        return f' <span class="pos" dir="ltr">{run}</span> '
    return f'{m.group("pre")}<span class="en" dir="ltr">{run}</span>{m.group("post")}'


def wrap_latin(html):
    parts = re.split(r"(<[^>]+>)", html)
    out = "".join(p if p.startswith("<") else LATIN.sub(_tag, p) for p in parts)
    out = re.sub(r"</span> ([،,.;])", r"</span>\1", out)  # no space before comma
    return re.sub(r" {2,}", " ", out).strip()


# 1) repair broken links
repaired = []


def repair(m):
    if GOOD_ATTRS.match(m.group(1)):
        return m.group(0)
    label = re.sub(r"<[^>]+>", "", m.group(2)).strip()
    repaired.append(label)
    return (
        f'<a href="x-dictionary:d:{label.replace(chr(34), "&quot;")}">{m.group(2)}</a>'
    )


text = ANCHOR_ANY.sub(repair, text)

# 2) collect overflow pages (@life, @@life, ...)
entries = ENTRY.findall(text)
mains, by_norm = set(), defaultdict(list)
for e in entries:
    t = attr(OPEN.match(e).group(1), "d:title") or ""
    if not t.startswith("@"):
        mains.add(t)
        if norm(t):
            by_norm[norm(t)].append(t)


def targets_for(base):
    if base in mains:
        return [base]
    return by_norm.get(norm(base), []) if norm(base) else []


pages = defaultdict(list)  # main title -> [(level, items)]
placed = set()  # overflow titles that found a main entry
for e in entries:
    title = attr(OPEN.match(e).group(1), "d:title") or ""
    if not title.startswith("@"):
        continue
    base = title.lstrip("@")
    tg = targets_for(base)
    if not tg:
        continue
    placed.add(title)
    items = [
        (t, l)
        for t, l in ANCHOR.findall(e)
        if not t.startswith("@") and norm(t) != norm(base)
    ]
    for main_title in tg:
        pages[main_title].append((len(title) - len(base), items))

stats = {"merged_pages": 0, "rewritten": 0, "orphans": 0}


def rewrite(m):
    e = m.group(0)
    open_tag = OPEN.match(e)
    title = attr(open_tag.group(1), "d:title") or ""
    if title.startswith("@"):
        if title in placed:
            stats["merged_pages"] += 1
            return ""
        stats["orphans"] += 1
        return e
    body_m, h1_m = BODY.search(e), H1.search(e)
    if not body_m or not h1_m:
        return e
    body = ANCHOR.sub(
        lambda a: "" if a.group(1).startswith("@") else a.group(0), body_m.group(1)
    )
    body = re.sub(r"<hr\s*/>", "", body)
    senses = []
    for line in (l.strip() for l in re.split(r"<br\s*/>", body)):
        if not re.sub(r"(&#160;|&nbsp;|\s)+", "", line):
            continue
        line = wrap_latin(line)
        mm = re.match(r"^<b>(.*?)\s*:\s*</b>\s*(.*)$", line, re.S)
        if mm:
            senses.append(
                f'<p class="sense"><span class="field">{mm.group(1).strip()}</span> {mm.group(2)}</p>'
            )
        else:
            senses.append(f'<p class="sense">{line}</p>')
    phrases = []
    for _, items in sorted(pages.get(title, []), key=lambda p: p[0]):
        phrases += items
    phrases = list(dict.fromkeys(phrases))
    block = ""
    if phrases:
        lis = "".join(
            f'<li><a href="x-dictionary:d:{t}">{l}</a></li>' for t, l in phrases
        )
        block = (
            f'\n<div class="related" d:priority="2" dir="rtl"><h2>کلمات مرتبط ({len(phrases)})</h2>'
            f'<ul dir="ltr">{lis}</ul></div>'
        )
    stats["rewritten"] += 1
    return (
        f"{open_tag.group(0)}\n{''.join(INDEX.findall(e))}\n{h1_m.group(0)}\n"
        f'<div class="fa" dir="rtl">\n'
        + "\n".join(senses)
        + f"\n</div>{block}\n</d:entry>"
    )


out = ENTRY.sub(rewrite, text)
CREDITS = """<d:entry id="front_back_matter" d:title="Front/Back Matter">
<h1>Persian English Dictionary - فرهنگ‌نامه فارسی انگلیسی</h1>
<div class="fa" dir="rtl">
<p class="sense">پاکسازی، ساختاردهی و طراحی: علی احسانفر</p>
<p class="sense">محتوا: متعلق به سازندگان اصلی واژه‌نامه‌ها.</p>
</div>
</d:entry>
"""
out = out.replace("</d:dictionary>", CREDITS + "</d:dictionary>")
open(dst, "w", encoding="utf-8").write(out)
print(f"repaired links: {len(repaired)}")
print(f"entries rewritten: {stats['rewritten']}")
print(f"overflow pages merged: {stats['merged_pages']}")
print(f"orphan overflow pages kept: {stats['orphans']}")
print(f"remaining links to @ pages: {len(re.findall(r'x-dictionary:d:@', out))}")
