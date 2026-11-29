# Release Guide

This guide covers preparing, verifying, and publishing a **MulImgViewerMacOS** release.

---

## 1. Update Version & Changelog

1. Set `__version__` in `src/mulimgviewer/release_version.py` (semantic version `X.Y.Z`, without a leading `v`).
2. Move release notes under a versioned heading in `CHANGELOG.md`.
3. Confirm `README.md` and `docs/` reflect any new UI features, flags, or packaging changes.

---

## 2. Run Verification Checks

```bash
conda activate mulimgviewer
python tools/packaging/self_check.py
python auto_test_scripts/run_tests.py --strict-skips
```

Confirm all tests pass and remove any local `auto_test_scripts/reports/` or `cache_frames/` directories before tagging.

---

## 3. Build & Verify the Apple Silicon `.dmg`

Using Docker (works on both Apple Silicon macOS and Linux):

```bash
./tools/packaging/build_macos_dmg_docker.sh
```

Or natively on macOS without Docker:

```bash
python tools/packaging/build_macos_dmg.py \
  --runtime-prefix "$CONDA_PREFIX" \
  --output dist/desktop/MulimgViewer-macOS-arm64.dmg \
  --verify
```

Record the SHA-256 checksum for the release notes:

```bash
shasum -a 256 dist/desktop/MulimgViewer-macOS-arm64.dmg
```

> **Note:** Keep `dist/` out of git commits (`.dmg` files exceed GitHub's 100 MiB git object limit). Upload `dist/desktop/MulimgViewer-macOS-arm64.dmg` as a **GitHub Release Asset** instead.

---

## 4. Tag & Publish on GitHub

```bash
git rev-parse HEAD
git tag -a "v$(python -c 'import src.mulimgviewer.release_version as v; print(v.__version__)')" -m "MulImgViewerMacOS release"
git push origin master --tags
```

Create a GitHub Release on `https://github.com/martyn-williams/MulImgViewerMacOS/releases`, paste the changelog and SHA-256 checksum, and attach `MulimgViewer-macOS-arm64.dmg`.

*(Optional — Developer ID Notarization)*: If you have an Apple Developer ID Application certificate, sign `MulimgViewer.app` with `codesign --deep --options runtime`, submit the `.dmg` via `xcrun notarytool submit --wait`, and staple with `xcrun stapler staple dist/desktop/MulimgViewer-macOS-arm64.dmg` to eliminate first-launch Gatekeeper prompts.
