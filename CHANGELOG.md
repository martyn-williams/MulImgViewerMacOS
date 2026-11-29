# Changelog

All notable changes to **MulImgViewerMacOS** are documented in this file. Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and [Semantic Versioning](https://semver.org/).

<!-- release-history -->

## Unreleased (MulImgViewerMacOS — macOS 27 & Apple Silicon Edition)

### Added
- **macOS 27 Liquid Glass UI (`src/mulimgviewer/src/macos_theme.py`)**:
  - Live **Appearance** menu supporting **System / Light / Dark Mode** and three glass opacity presets (**Clear**, **Balanced**, **Tinted**).
  - Custom-painted floating concentric Liquid Glass capsule toolbar with 4×-supersampled Retina (`1x`/`2x`) SF-Symbol-inspired monochrome vector icons and macOS Blue (`#007AFF`) active accents.
  - Concentric rounded Liquid Glass inspector cards with hairline borders, specular top rim highlights, and themed auxiliary windows (`About`, `PathSelectFrame`, `IndexTable`).
  - Native macOS Cocoa chrome integration (`titlebarAppearsTransparent`, `NSAppearance` synchronization, and matching window backgrounds via `ctypes`/`objc`).
- **Dockerized Apple Silicon `.app` & `.dmg` Packaging (`docker/macos-dmg/`, `tools/packaging/build_macos_dmg_docker.sh`, `tools/packaging/build_macos_dmg.py`)**:
  - One-command Docker mount-and-build (`./tools/packaging/build_macos_dmg_docker.sh`) works natively on both Apple Silicon macOS (Docker Desktop) and Linux (`x86_64`/`arm64`), caching the Conda-Forge `osx-arm64` runtime and DMG/signing tools inside the image.
  - Builds a self-contained `arm64` `MulimgViewer.app` bundle and compressed UDZO `MulimgViewer-macOS-arm64.dmg` with a Retina macOS 27 squircle `.icns` icon (`32px–1024px`), `/Applications` symlink, and first-launch Gatekeeper README.
  - Supports both native macOS (`codesign` + `hdiutil`) and Docker/Linux cross-platform (`rcodesign` + `mkfs.hfsplus` + `hfs_populate` + `dmg`) builds with Mach-O relocation verification and round-trip DMG validation.
- **macOS Desktop Integration**:
  - Added Finder/Dock `MacOpenFiles`, `MacOpenFile`, and `MacReopenApp` handlers, `SetAppName`/`SetAppDisplayName`, and LaunchServices `-psn_*` argument filtering.
  - Added `CMD`/`COMMAND` modifier support in hotkey parsing.

### Fixed
- **NumPy 2.x Compatibility (`data.py`)**: Replaced `np.sort` on path lists (which produced `np.str_` scalars causing `os.scandir` to yield `bytes` and raise `TypeError`) with Python `sorted(str(...))`, guarded empty image/video counts, and filtered `.DS_Store`, `._*`, hidden dotfiles, and `Thumbs.db`.
- **Read-Only `.app` Bundle Support (`utils.py`, `configuration.py`, `utils_img.py`, `video_manager.py`, `main.py`)**:
  - Resolved writable user config directory (`~/Library/Application Support/MulimgViewer/configs`, overridable via `MULIMGVIEWER_CONFIG_DIR`) and cache directory (`~/Library/Caches/MulimgViewer/cache_frames`, overridable via `MULIMGVIEWER_CACHE_DIR`) when launched from read-only `/Applications/MulimgViewer.app`.
  - Validated restored window positions against active multi-display bounds so windows never open off-screen or behind the macOS menu bar.
- **macOS UI, Input, Font & PDF Fixes (`main.py`, `utils_img.py`, `localization.py`, `video_source.py`, `pipeline_executor.py`)**:
  - Fixed missing `import json` (`NameError` in custom algorithm template creation) and replaced deprecated `Thread.setDaemon(True)` with `daemon = True`.
  - Fixed `SetStyle` → `SetWindowStyleFlag` on video entry controls so `wx.TE_PROCESS_ENTER` triggers reliably.
  - Replaced full-system `.ttc` font scanning with fast bundled + curated macOS font discovery, and fixed ReportLab PDF export crashes on `.ttc`/`.otf` system fonts with bundled TTF / Helvetica fallback.
  - Fixed macOS trackpad & Magic Mouse wheel scrolling (`GetWheelDelta() > 0`, native event modifiers, `event.Skip()`), skipped `SetDoubleBuffered(True)` / `BG_STYLE_PAINT` on `__WXMAC__`, and preserved `wx.Choice` selection across language switches on wxOSX.
  - Fixed `PIL2wx` non-RGBA conversion, `gap_y` check typo, `delete_box`/`draw_color_change` `IndexError`, right-image scroll X/Y swap, double context-menu popup, `wx.FileDialog` wildcard formatting, and `select_video` `UnboundLocalError`.

### Documentation
- Rewrote `README.md`, `CHANGELOG.md`, and the complete `docs/` manual in English for **MulImgViewerMacOS**.

---

## Upstream 3.9.7 (nachifur/MulimgViewer)

- Multi-language UI (15 languages) with persistent language configuration.
- Synchronized multi-video playback with deep-seek prioritization and two-tier background frame caching.
- Four Power Modes (`Eco`, `Balanced`, `Performance`, `Maximum`) and interleaved decoding/algorithm/stitching pipelines.
- Custom algorithm side-by-side comparison, bidirectional Index Table with Excel export, and background export (PNG, JPG, PDF) with pause/resume.
- Manual zoom box color selection, separate box border widths for images and magnifiers, `Ctrl+H` chrome toggle, and RGBA transparency fixes.
