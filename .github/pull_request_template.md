## Summary

<!-- What does this PR change, and why? One or two sentences. -->

## Type

- [ ] Translation correction / اصلاح ترجمه
- [ ] New entry / ورودی جدید
- [ ] Formatting or CSS / قالب‌بندی یا CSS
- [ ] Tooling or documentation / ابزار یا مستندات

## Entries changed

<!-- List each title and file, for example:

| Title | File | Change |
| --- | --- | --- |
| life | data/l.xml | corrected Persian meaning |
| example | data/e.xml | new entry |
-->

| Title | File | Change |
| --- | --- | --- |
|  |  |  |

## Validation

- [ ] `python3 scripts/validate.py` reports **0 errors**
- [ ] `python3 scripts/assemble.py --write-manifest` ran and `data/MANIFEST` is committed
- [ ] `xmllint --noout data/*.xml` passes
- [ ] New/changed ids are unique; no title starts with `@`
- [ ] `d:index` values and titles match the entry title
- [ ] XML is escaped (`&amp;`, `&apos;`)
- [ ] `.pos` / `.en` spans are valid; no stray `:)` / `(:)`
- [ ] Dead links are reported, not deleted without a known target
- [ ] `make build` and a manual Dictionary check, if macOS + DDK are available
- [ ] No built bundles, `dist/`, `build/objects/`, or DDK files are committed

## Notes for the maintainer

<!-- Warnings you saw, links you could not resolve, screenshots, etc. -->
