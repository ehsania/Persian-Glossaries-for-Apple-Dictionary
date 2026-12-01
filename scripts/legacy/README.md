# Legacy scripts

These scripts produced the first cleaned XML from the Babylon dump. They are
kept for reference and remain runnable:

```sh
python3 scripts/legacy/build_clean.py RAW.xml CLEAN.xml
python3 scripts/legacy/check-orphan.py CLEAN.xml
```

They are superseded by `scripts/assemble.py` and `scripts/validate.py`. The raw
`Dictionary-backup.xml` is not committed to this repository; it is a broken XML
dump (invalid apostrophe attributes) and is archived outside the repo.
