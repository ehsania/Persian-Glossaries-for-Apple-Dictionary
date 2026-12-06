# Persian–English Glossary for macOS Dictionary

Open-source Persian–English glossary packaged as a `.dictionary` bundle for Apple's Dictionary app.
Data originates from Babylon glossaries, converted by ehsania's repo and cleaned here.

Linear project: none yet (maintainer will add one when needed).

## Working agreement

- Reply to the maintainer in the language they write in (usually Persian). Code, commits, and docs in English; user-facing docs bilingual (fa + en).
- Work on a branch, small logical commits. NEVER push, tag, create a release, or delete files without asking first.
- Do not invent facts about data sources or licenses. Mark unknowns as `TODO(maintainer)`.
- Never commit: Apple's Dictionary Development Kit, Apple's DefaultStyle.css (ours is written from scratch), or built `.dictionary` bundles (those go to GitHub Releases).
- Keep credits: README, CREDITS.md, LICENSE (MIT, maintainer's name), LICENSE-upstream, and the in-dictionary Front/Back Matter entry must stay accurate.

## Pipeline

data/{a..z,_other}.xml → scripts/assemble.py → build/Persian-English-Dictionary.xml → `xmllint --noout` → `make -C build` (DDK) → build/objects/*.dictionary → dist/ (zip + dmg)

- DDK path is set via `DICT_BUILD_TOOL_DIR` in build/Makefile (typically `/Library/Developer/Extras/Dictionary Development Kit`).
- Build inputs live in `build/`: `Makefile`, `DefaultStyle.css`, `Info.plist`.
- Build takes minutes (~156k entries). `make install` copies to ~/Library/Dictionaries.
- CI can only run validation (no DDK). Release builds are done locally by the maintainer.

## Entry format (clean)

```xml
<d:entry id="..." d:title="word">
<d:index d:value="word" d:title="word"/>
<h1>word</h1>
<div class="fa" dir="rtl">
  <p class="sense">…<span class="pos" dir="ltr">vt</span> …</p>
  <p class="sense"><span class="field">علوم مهندسی</span> راکد</p>
</div>
<div class="related" d:priority="2" dir="rtl"><h2>کلمات مرتبط (N)</h2><ul dir="ltr"><li><a href="x-dictionary:d:phrase">phrase</a></li></ul></div>
</d:entry>
```

CSS classes: `h1`, `.fa`, `.sense`, `.field`, `.pos`, `.en`, `.related`. System fonts only (`-apple-system, system-ui`; headword `ui-serif, "New York"`, weight 600). Look should resemble Apple's dictionaries, but never copy Apple's CSS.

## Known data pitfalls (already solved once — keep them solved)

- Babylon "overflow" pages (`@word`, `@@word`, …) are merged into the main entry's `.related` list and removed. Titles can differ only in punctuation/spaces (`air brake` vs `air-brake`), so match with a casefolded, punctuation-stripped key.
- Links with apostrophes were broken (invalid XML attributes). Rebuild `href` from the link label.
- POS tags (`adj&adv.`, `vt`, `vi&n`, `n`) are stored with scrambled `: ( )` around them. Wrap in `<span class="pos" dir="ltr">`, drop the stray punctuation, wrap other Latin runs in `.en`. The grouping of meanings under tags is ambiguous in the source — don't "fix" it without a second source.
- Always XML-escape (`&amp;`, `&apos;`). Run `xmllint --noout` after every transformation.
- Entry `id`s must be unique; no entry title may start with `@`.
- `x-dictionary:d:<title>` links are used (by title). Whether they work inside the Look Up popup is unverified; `x-dictionary:r:<id>` is Apple's documented form.
- Look Up popup caches: after install, quit Dictionary and host apps, toggle the dictionary in Settings, or log out. Change `CFBundleName` temporarily to verify which build is loaded.
- Never keep an empty `DCSDictionaryXSL` key in `build/Info.plist`. When it is present but empty, Dictionary treats the first file in `Contents/Resources/` as its stylesheet. Now that `icon.icns` lives there, that file is parsed as XML, the transform fails, and every entry renders with a title but no meanings. Omit the key entirely unless a real `.xsl` is shipped.

## Definition of done for any data change

`scripts/validate.py` passes → assemble → xmllint → make → manual check of `life`, `still`, one phrase link, one RTL entry.
