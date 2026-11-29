<p align="center">
  <img src="docs/media/macos27-icon.png" width="144" height="144" alt="MulImgViewerMacOS icon">
</p>

<h1 align="center">MulImgViewerMacOS</h1>

<p align="center">
  <strong>Native Apple Silicon (M1–M6) multi-image &amp; multi-video comparison viewer with a macOS 27 Liquid Glass UI.</strong>
</p>

<p align="center">
  <a href="docs/resources/install.md">Install &amp; DMG Guide</a> ·
  <a href="docs/resources/usage.md">Usage Walkthroughs</a> ·
  <a href="docs/resources/interface.md">UI &amp; Shortcuts</a> ·
  <a href="docs/resources/settings.md">Inspector Reference</a> ·
  <a href="docs/dev/dev.md">Developer &amp; Build Guide</a> ·
  <a href="CHANGELOG.md">Changelog</a>
</p>

---

## Overview

**MulImgViewerMacOS** is a modernized macOS Apple Silicon edition of [MulimgViewer](https://github.com/nachifur/MulimgViewer) built for comparing multiple image datasets, synchronized video streams, and custom image-processing algorithms side by side.

- **Native Apple Silicon (`arm64`)**: Packaged with a 100% `arm64` Python 3.11 + wxPython Cocoa + FFmpeg + PyAV + Pillow + NumPy 2.x runtime for M1 through M6 MacBook Pro / Mac desktops.
- **macOS 27 Liquid Glass Interface**:
  - Live **System / Light / Dark Mode** switching plus **3 Liquid Glass density presets** (`Clear`, `Balanced`, `Tinted`) in the **Appearance** menu.
  - Floating concentric glass capsule toolbar with 4×-supersampled Retina (`1x`/`2x`) SF-Symbol-inspired monochrome vector icons and macOS Blue (`#007AFF`) active tool accents.
  - Rounded Liquid Glass inspector cards with crisp hairline borders, specular top rim highlights, and native macOS Cocoa titlebar translucency (`NSAppearance` & `titlebarAppearsTransparent`).
  - macOS 27 Retina squircle `.icns` app icon (`32px–1024px`).
- **macOS & Stability Fixes**:
  - Fixed NumPy 2.x `os.scandir` crash on directory loads and filtered macOS `.DS_Store` / `._*` AppleDouble metadata files.
  - Read-only `/Applications/MulimgViewer.app` support: configs automatically persist in `~/Library/Application Support/MulimgViewer/configs` and video caches in `~/Library/Caches/MulimgViewer/cache_frames`.
  - Native Finder/Dock integration (`MacOpenFiles`, `MacReopenApp`, `-psn_*` filtering), smooth trackpad/Magic Mouse scrolling, `Cmd` hotkey parsing, fast macOS font enumeration, and safe `.ttc`/`.otf` PDF export fallbacks.

| Light Mode (Liquid Glass) | Dark Mode (Liquid Glass) |
| :---: | :---: |
| ![MulImgViewerMacOS Light Mode](docs/media/macos27-light.png) | ![MulImgViewerMacOS Dark Mode](docs/media/macos27-dark.png) |

---

## Quick Start on macOS (Apple Silicon)

### Option 1: Install from `.dmg`

1. Download `MulimgViewer-macOS-arm64.dmg` from the [Releases](https://github.com/martyn-williams/MulImgViewerMacOS/releases) page (or build it locally with `tools/packaging/build_macos_dmg.py`).
2. Double-click the `.dmg` and drag **MulimgViewer.app** into **Applications**.
3. **First Launch (Gatekeeper Notice):** Because community builds are ad-hoc signed rather than Apple Developer ID notarized, macOS may prompt on first launch:
   - **Finder:** Control-click (or Right-click) `/Applications/MulimgViewer.app` → **Open** → **Open** (or allow in **System Settings → Privacy & Security → Open Anyway**).
   - **Terminal:**
     ```bash
     xattr -cr /Applications/MulimgViewer.app
     open /Applications/MulimgViewer.app
     ```
4. *(Optional)* Verify the bundled runtime, GUI, FFmpeg/FFprobe, PyAV, and PNG/PDF/Excel export pipelines:
   ```bash
   /Applications/MulimgViewer.app/Contents/MacOS/MulimgViewer --self-check
   ```

### Option 2: Run from Source (macOS / Linux / Windows)

```bash
git clone git@github.com:martyn-williams/MulImgViewerMacOS.git
cd MulImgViewerMacOS
conda env create -f environment.yml
conda activate mulimgviewer
# On macOS, install python.app for Cocoa GUI focus:
conda install -y -c conda-forge python.app
pythonw MulimgViewer.py
```

### Option 3: Build Your Own Apple Silicon `.dmg` in Docker (Recommended)

One command mounts your current checkout into a self-contained Docker container (with cached `osx-arm64` runtime + DMG/code-signing tools), builds, and verifies `dist/desktop/MulimgViewer-macOS-arm64.dmg`. Works natively on both **Apple Silicon Macs (Docker Desktop)** and **Linux (`x86_64` / `arm64`)**:

```bash
./tools/packaging/build_macos_dmg_docker.sh
```

After the first run caches the `osx-arm64` runtime layer, subsequent rebuilds after code changes finish in under a minute. Pass `--rebuild-image` after updating `environment.yml`, or `--output dist/desktop/custom.dmg` for a custom filename.

*(Prefer building without Docker on macOS? Run `python tools/packaging/build_macos_dmg.py --runtime-prefix "$CONDA_PREFIX" --verify` directly.)*

See [docs/resources/install.md](docs/resources/install.md) and [docs/dev/dev.md](docs/dev/dev.md) for full Docker and native macOS build instructions.

---

## Core Workflows

### 1. Synchronized Multi-Video Playback
Compare multiple video streams side by side with frame-accurate stepping, multi-tier caching, and adaptive playback budgets (`Eco`, `Balanced`, `Performance`, `Maximum`).

![Parallel video playback](docs/media/parallel-playback.gif)

### 2. Multi-Frame Strip Comparison
Enable **Multiple frames per source** and set **Per source** (for example `1,3`) to inspect consecutive frames from each source on a single page.

![Consecutive frames per source](docs/media/walkthrough-frames.gif)

### 3. Synchronized Multi-Box Magnifier
Draw one or more magnification boxes on any image to inspect identical regions across every source simultaneously—ideal for paper figures and super-resolution comparisons.

![Synchronized detail magnifier](docs/media/walkthrough-magnifier.gif)

### 4. Bidirectional Index Table & Excel Export
Press **F2** to trace any displayed tile back to its original file path or video frame timestamp, jump directly to pages by double-clicking, or export the index to Excel.

![Index table lookup](docs/media/walkthrough-index.gif)

### 5. Parallel Sample Picking & Background Export
Click any position in a parallel grid and press **Cmd+S** / **Ctrl+S** to export stitched comparisons, selected source files, or zoom crops as PNG, JPG, or PDF in the background.

![Parallel sample selection](docs/media/walkthrough-parallel-picks.gif)

### 6. Custom Algorithm Comparison
Place Python/Pillow processing kernels under `src/mulimgviewer/src/custom_func/` to view original inputs alongside one or more algorithm outputs in real time.

![Original vs algorithm output](docs/media/walkthrough-algorithm.gif)

### 7. 1:1 Pixel Detail Comparison Across 4K+ Images
Hide full frames while keeping **Magnifier** and **Title** enabled at `1,1` scale to compare native-resolution crops across ten or more ultra-high-resolution sources on one screen.

![Native 1:1 crop comparison](docs/media/walkthrough-sr-detail.gif)

---

## Documentation

| Guide | Description |
| --- | --- |
| [Installation & DMG Packaging](docs/resources/install.md) | Installing on Apple Silicon macOS, Gatekeeper notes, source setup, and self-checks |
| [Usage Walkthroughs](docs/resources/usage.md) | Step-by-step guides for video comparison, magnifiers, selection, and algorithms |
| [Interface, Appearance & Shortcuts](docs/resources/interface.md) | macOS 27 Liquid Glass toolbar, Appearance menu, trackpad gestures, and hotkeys |
| [Inspector Settings Reference](docs/resources/settings.md) | Detailed parameter reference for every sidebar section |
| [Tips & Large Images](docs/resources/large-images.md) | Sample alignment, multi-video timestamps, memory budgets, and 1:1 SR comparisons |
| [Developer Guide](docs/dev/dev.md) | Codebase map, custom algorithm API, regression suite, and DMG builder internals |
| [Release Guide](docs/dev/release.md) | Versioning, testing, and publishing releases |

---

## Credits & License

**MulImgViewerMacOS** is derived from [nachifur/MulimgViewer](https://github.com/nachifur/MulimgViewer) by Jiawei Liu and contributors, redistributed under the **GNU General Public License v3.0 (GPL-3.0)**. See [LICENSE](LICENSE) and [docs/misc/acknowledgements.md](docs/misc/acknowledgements.md).

If you use MulimgViewer in academic research, please cite the original upstream project:

```bibtex
@software{MulimgViewer,
  author  = {Liu, Jiawei},
  license = {GPL-3},
  title   = {{MulimgViewer: A multi-image viewer for image comparison and image stitching}},
  url     = {https://github.com/nachifur/MulimgViewer}
}
```
