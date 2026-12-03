# Homebrew cask

The cask template lives here and is rendered by `scripts/build_cask.py`.

```sh
make dist
python3 scripts/build_cask.py --tap-dir ../homebrew-glossaries
```

That writes `../homebrew-glossaries/Casks/persian-english-glossary.rb` with:

- `version` from the latest git tag (`v1.0.0` -> `1.0.0`)
- `sha256` from `dist/SHA256SUMS`
- `url` pointing at the GitHub release asset
- `dictionary` stanza installing the bundle into `~/Library/Dictionaries`

For a local test, serve `dist/` and override the URL:

```sh
python3 -m http.server 8765 --directory dist
python3 scripts/build_cask.py \
  --url http://127.0.0.1:8765/Persian-English-Dictionary.zip \
  --tap-dir /opt/homebrew/Library/Taps/ehsania/homebrew-glossaries
brew install --cask ehsania/glossaries/persian-english-glossary
```
