import re, sys

text = open(sys.argv[1], encoding="utf-8").read()
ENTRY = re.compile(r"<d:entry\b[^>]*>.*?</d:entry>", re.S)

def title(e):
    m = re.search(r'<d:entry\b[^>]*?d:title="([^"]*)"', e)
    return m.group(1) if m else ""

def norm(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())

entries = ENTRY.findall(text)
mains = {}
for e in entries:
    t = title(e)
    if not t.startswith("@"):
        mains.setdefault(norm(t), t)

orph = [e for e in entries if title(e).startswith("@")]
near, none = [], []
for e in orph:
    base = title(e).lstrip("@")
    (near if norm(base) in mains else none).append((title(e), mains.get(norm(base)), e))

print(f"orphans: {len(orph)}")
print(f"  main entry exists with a slightly different title: {len(near)}")
print(f"  no main entry at all: {len(none)}")
print("\n-- near matches (orphan -> existing main) --")
for o, m, _ in near[:10]:
    print(f"  {o!r} -> {m!r}")
print("\n-- no main entry (sample) --")
for o, _, e in none[:10]:
    body = re.sub(r"<[^>]+>", " ", e)
    body = re.sub(r"\s+", " ", body)[:110]
    print(f"  {o!r}: {body}")
