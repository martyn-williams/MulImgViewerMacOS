# Localization Guide

## UI Languages

MulImgViewerMacOS ships with 15 desktop UI languages registered in `src/mulimgviewer/src/languages.py`:

- English defaults live directly in the source widgets and `src/mulimgviewer/src/localization.py`.
- Chinese and Spanish tables live in `src/mulimgviewer/src/translations_zh.py` and `translations_es.py`.
- All other languages live as UTF-8 JSON dictionaries under `src/mulimgviewer/src/locales/<code>.json`.

### Updating UI Translations

1. Use the exact English UI string as the dictionary key.
2. Preserve format placeholders (`{0}`, `%s`, etc.), shortcut suffixes, algorithm names, and technical terms.
3. Verify live switching via the **Language** menu and ensure `wx.Choice` selections remain intact on macOS (`wxOSX`).
4. Run the configuration tests to verify language persistence across Save, Load, and Reset.

---

## Documentation

In **MulImgViewerMacOS**, all source Markdown documentation under `docs/` is authored in English. If you build HTML docs locally with Sphinx:

```bash
python -m pip install -r docs/requirements.txt
python -m sphinx -E -b html docs docs/_build/html
```
