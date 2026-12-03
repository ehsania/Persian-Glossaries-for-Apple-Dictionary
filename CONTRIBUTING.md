# Contributing

Thanks for helping improve the dictionary. The content lives in plain XML, so
most fixes are small and reviewable.

[فارسی ↓](#fa)

## Quick start

```sh
git clone https://github.com/ehsania/Persian-Glossaries-for-Apple-Dictionary.git
cd Persian-Glossaries-for-Apple-Dictionary
python3 scripts/validate.py
```

You need Python 3 and `xmllint` for validation. Building the `.dictionary`
bundle additionally needs macOS and Apple's Dictionary Development Kit.

## Data layout

- `data/a.xml` … `data/z.xml` and `data/_other.xml`
- Each file is a complete `<d:dictionary>` document.
- One entry per block: `<d:entry …> … </d:entry>`.
- Entries are sorted by `(casefolded title, title, id)`.
- Titles starting with `a`–`z` go in that letter's file; everything else
  (digits, Persian, accented letters, punctuation) goes in `_other.xml`.
- `data/MANIFEST` stores the entry count and a normalized SHA-256. It must be
  regenerated after every data change.

## Fix an entry

Find the block:

```sh
grep -n 'd:title="life"' data/*.xml
```

Then:

- Keep the entry's `id` unchanged.
- Keep `d:index d:value`, `d:index d:title`, `d:title`, and `<h1>` identical.
- Correct only the meaning text, POS tag, field label, or related links.
- Keep the entry in its sorted position.
- XML-escape `&` as `&amp;` and `'` as `&apos;` when needed.

Do not renumber ids or rewrite unrelated entries.

## Add a word

1. Choose the file from the first letter of the title. Use `_other.xml` for
   digits, Persian titles, or accented Latin letters.
2. Add the block in sorted position:

```xml
<d:entry id="user-example" d:title="example">
<d:index d:value="example" d:title="example"/>
<h1>example</h1>
<div class="fa" dir="rtl">
<p class="sense"><span class="pos" dir="ltr">n</span> نمونه</p>
</div>
</d:entry>
```

3. Use a unique id. New entries should use `user-<slug>` (for example
   `user-example`); existing generated ids look like `_2163`.
4. Use the existing CSS classes:
   - `.fa` and `dir="rtl"` for the Persian block
   - `<p class="sense">` for each sense
   - `<span class="pos" dir="ltr">` for a part of speech
   - `<span class="en" dir="ltr">` for Latin words
   - `<span class="field">` for a subject label
   - `.related` only when you have valid related-phrase links
5. Add related phrases only when the target entry exists. Links use the target
   title: `href="x-dictionary:d:example phrase"`.
6. Titles must not start with `@`.

## Validate

```sh
python3 scripts/validate.py
python3 scripts/assemble.py --write-manifest
xmllint --noout data/*.xml
```

- `validate.py` must report **0 errors**. Warnings are listed for the
  maintainer and do not fail the run.
- Dead `x-dictionary:d:` links are warnings. Do not delete them just to make
  the warning disappear; fix them only when you know the correct target.
- After changing data, regenerate `data/MANIFEST` and commit it. CI fails when
  the manifest does not match.

CI runs `validate.py` and assembles the XML; it does not need the Dictionary
Development Kit.

## Preview locally

On macOS with Apple's Dictionary Development Kit:

```sh
make check-tools
make build
make install
```

`make install` replaces the bundle in `~/Library/Dictionaries`. Back up your
existing copy first if you need it. Then open Dictionary → Settings, enable the
dictionary, and quit/reopen Dictionary and the host app if Look Up caches an
old build.

Without the DDK, validation is still possible; CI will assemble the XML.

## Commit and pull request

- Work on a small branch, for example `fix/life` or `add/example`.
- Do not commit `dist/`, `build/objects/`, `.dictionary` bundles, or Apple's
  Dictionary Development Kit.
- Describe the entries you changed and include the validation output.
- The PR template contains the full checklist.

## Content and license

Dictionary content belongs to the original glossary authors; see
[CREDITS.md](CREDITS.md). Only contribute text you have the right to share.
Tooling, CSS, cleanup, and structure are MIT-licensed; see [LICENSE](LICENSE).

---

<a id="fa"></a>

<div dir="rtl" lang="fa">

[English ↑](#contributing)

# مشارکت

ممنون که به بهتر شدن واژه‌نامه کمک می‌کنید. داده‌ها XML ساده هستند و بیشتر
اصلاح‌ها کوچک و قابل بازبینی‌اند.

## شروع سریع

```sh
git clone https://github.com/ehsania/Persian-Glossaries-for-Apple-Dictionary.git
cd Persian-Glossaries-for-Apple-Dictionary
python3 scripts/validate.py
```

برای اعتبارسنجی به Python 3 و `xmllint` نیاز دارید. ساخت بستهٔ `.dictionary`
علاوه بر آن به macOS و Dictionary Development Kit اپل نیاز دارد.

## ساختار داده

- `data/a.xml` تا `data/z.xml` و `data/_other.xml`
- هر فایل یک سند کامل `<d:dictionary>` است.
- هر ورودی یک بلوک است: `<d:entry …> … </d:entry>`.
- ورودی‌ها بر اساس `(عنوان casefold‌شده، عنوان، id)` مرتب شده‌اند.
- عنوان‌های شروع‌شده با `a` تا `z` در فایل همان حرف‌اند؛ بقیه (اعداد، فارسی،
  حروف accents، نقطه‌گذاری) در `_other.xml`.
- `data/MANIFEST` تعداد ورودی‌ها و SHA-256 نرمال‌شده را نگه می‌دارد و بعد از هر
  تغییر داده باید بازتولید شود.

## اصلاح یک ورودی

بلوک را پیدا کنید:

```sh
grep -n 'd:title="life"' data/*.xml
```

سپس:

- `id` ورودی را تغییر ندهید.
- `d:index d:value`، `d:index d:title`، `d:title` و `<h1>` باید یکسان بمانند.
- فقط معنی، نقش دستوری، برچسب حوزه یا لینک‌های مرتبط را اصلاح کنید.
- ورودی را در جای مرتب خود نگه دارید.
- `&` را به `&amp;` و `'` را در صورت نیاز به `&apos;` تبدیل کنید.

شناسه‌ها را دوباره شماره‌گذاری نکنید و ورودی‌های بی‌ربط را بازنویسی نکنید.

## افزودن واژه

۱. فایل را از حرف اول عنوان انتخاب کنید. برای اعداد، عنوان‌های فارسی یا حروف
لاتین accents از `_other.xml` استفاده کنید.
۲. بلوک را در جای مرتب اضافه کنید:

```xml
<d:entry id="user-example" d:title="example">
<d:index d:value="example" d:title="example"/>
<h1>example</h1>
<div class="fa" dir="rtl">
<p class="sense"><span class="pos" dir="ltr">n</span> نمونه</p>
</div>
</d:entry>
```

۳. شناسهٔ یکتا بگذارید. ورودی‌های جدید باید `user-<slug>` باشند (مثلاً
`user-example`)؛ شناسه‌های تولیدشدهٔ فعلی شبیه `_2163` هستند.
۴. از کلاس‌های CSS موجود استفاده کنید:
   - `.fa` و `dir="rtl"` برای بلوک فارسی
   - `<p class="sense">` برای هر معنی
   - `<span class="pos" dir="ltr">` برای نقش دستوری
   - `<span class="en" dir="ltr">` برای واژه‌های لاتین
   - `<span class="field">` برای برچسب حوزه
   - `.related` فقط وقتی لینک عبارت مرتبط معتبر دارید
۵. عبارت مرتبط را فقط وقتی اضافه کنید که ورودی مقصد وجود دارد. لینک با عنوان
مقصد ساخته می‌شود: `href="x-dictionary:d:example phrase"`.
۶. عنوان نباید با `@` شروع شود.

## اعتبارسنجی

```sh
python3 scripts/validate.py
python3 scripts/assemble.py --write-manifest
xmllint --noout data/*.xml
```

- `validate.py` باید **۰ خطا** بدهد. هشدارها برای نگه‌دارنده فهرست می‌شوند و
  اجرا را متوقف نمی‌کنند.
- لینک‌های مردهٔ `x-dictionary:d:` هشدارند. برای حذف هشدار، لینک را پاک نکنید؛
  فقط وقتی مقصد درست را می‌دانید اصلاح کنید.
- بعد از تغییر داده، `data/MANIFEST` را بازتولید و کامیت کنید. اگر منیفست با
  داده‌ها هم‌خوان نباشد، CI خطا می‌دهد.

CI فقط `validate.py` را اجرا و XML را مونتاژ می‌کند؛ به Dictionary Development
Kit نیاز ندارد.

## پیش‌نمایش محلی

روی macOS با Dictionary Development Kit اپل:

```sh
make check-tools
make build
make install
```

`make install` بسته را در `~/Library/Dictionaries` جایگزین می‌کند. اگر نسخهٔ
فعلی را لازم دارید، اول از آن پشتیبان بگیرید. سپس در Dictionary → Settings
واژه‌نامه را فعال کنید و اگر Look Up نسخهٔ قدیمی را نشان می‌دهد، Dictionary و
برنامهٔ میزبان را ببندید و دوباره باز کنید.

بدون DDK هم اعتبارسنجی ممکن است؛ CI XML را مونتاژ می‌کند.

## کامیت و Pull Request

- روی یک شاخهٔ کوچک کار کنید، مثلاً `fix/life` یا `add/example`.
- `dist/`، `build/objects/`، بسته‌های `.dictionary` یا Dictionary Development
  Kit اپل را کامیت نکنید.
- ورودی‌های تغییرکرده را توضیح دهید و خروجی اعتبارسنجی را بگذارید.
- چک‌لیست کامل در قالب PR است.

## محتوا و مجوز

محتوای واژه‌نامه متعلق به نویسندگان اصلی است؛ [CREDITS.md](CREDITS.md) را
ببینید. فقط متنی را مشارکت دهید که حق اشتراکش را دارید. ابزارها، CSS، پاک‌سازی
و ساختار با مجوز MIT هستند؛ [LICENSE](LICENSE).

</div>
