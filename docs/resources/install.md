# Installation & Packaging

## 1. Install on macOS (Apple Silicon M1–M6)

Download **`MulimgViewer-macOS-arm64.dmg`** from the [MulImgViewerMacOS Releases](https://github.com/martyn-williams/MulImgViewerMacOS/releases) page (or build it yourself using the DMG builder below).

1. Double-click `MulimgViewer-macOS-arm64.dmg`.
2. Drag **MulimgViewer.app** into the **Applications** folder shortcut.
3. Eject the disk image.

### First Launch (macOS Gatekeeper Notice)

Community builds are native Apple Silicon (`arm64`) and **ad-hoc signed** rather than Apple Developer ID notarized. On first launch, macOS Gatekeeper may warn about an unidentified developer.

- **Option A (Finder):**
  1. Open `/Applications` in Finder.
  2. Control-click (or Right-click) **MulimgViewer.app** and choose **Open**.
  3. Confirm **Open** (or allow under **System Settings → Privacy & Security → Open Anyway**).
- **Option B (Terminal):**
  ```bash
  xattr -cr /Applications/MulimgViewer.app
  open /Applications/MulimgViewer.app
  ```

### Built-In Self-Check

The `.app` bundle ships with a self-contained Apple Silicon runtime (Python 3.11, wxPython Cocoa, FFmpeg, FFprobe, PyAV, Pillow, NumPy, ReportLab, and XlsxWriter). Run the self-check from Terminal to verify every subsystem:

```bash
/Applications/MulimgViewer.app/Contents/MacOS/MulimgViewer --self-check
```

A healthy installation prints:

```text
PASS: native window, icon, FFmpeg, FFprobe, PyAV, PNG, algorithm, PDF and Excel
```

### User Data Directories on macOS

When running from a read-only `/Applications/MulimgViewer.app` bundle, MulImgViewerMacOS stores writable user data in standard macOS Library folders:

| Data | Default macOS Location | Override Environment Variable |
| --- | --- | --- |
| User settings & custom configs | `~/Library/Application Support/MulimgViewer/configs` | `MULIMGVIEWER_CONFIG_DIR` |
| Video frame cache | `~/Library/Caches/MulimgViewer/cache_frames` | `MULIMGVIEWER_CACHE_DIR` |

---

## 2. Run from Source (macOS, Linux, Windows)

Install Git and Conda (Miniforge/Micromamba recommended on Apple Silicon), then run:

```bash
git clone git@github.com:martyn-williams/MulImgViewerMacOS.git
cd MulImgViewerMacOS
conda env create -f environment.yml
conda activate mulimgviewer
python tools/check_video_tools.py
```

- **macOS (Cocoa framework launcher required by wxPython):**
  ```bash
  conda install -y -c conda-forge python.app
  pythonw MulimgViewer.py
  ```
- **Linux / Windows:**
  ```bash
  python MulimgViewer.py
  ```

### Verify Source Installation

| Check | Action | Expected Result |
| --- | --- | --- |
| GUI & images | Launch the app, choose **Sequential**, and open `auto_test_scripts/assets/images/source_001` | Images display and step cleanly across pages |
| Video tools | Run `python tools/check_video_tools.py` | Prints executable paths for Python, `ffmpeg`, and `ffprobe` |
| Dual-video playback | Open `docs/media/example-videos` in **Parallel auto** with **Video mode** checked | `Cat.mp4` and `Sunset.mp4` appear side by side and advance together |

If FFmpeg or FFprobe is missing in a custom environment, install it via `conda install -c conda-forge ffmpeg`, or point `FFMPEG_BINARY` and `FFPROBE_BINARY` to custom binaries.

---

## 3. Build an Apple Silicon `.dmg` Yourself

### One-Command Docker Build (Recommended — macOS & Linux)

The repository includes a self-contained Docker builder ([`docker/macos-dmg/Dockerfile`](../../docker/macos-dmg/Dockerfile)) and wrapper script ([`tools/packaging/build_macos_dmg_docker.sh`](../../tools/packaging/build_macos_dmg_docker.sh)) that bind-mounts your current working tree into `/workspace` and writes the verified `.dmg` back to `dist/desktop/MulimgViewer-macOS-arm64.dmg`:

```bash
./tools/packaging/build_macos_dmg_docker.sh
```

- Works natively on both **Apple Silicon macOS (Docker Desktop)** and **Linux (`x86_64` / `arm64`)**.
- Caches the Conda-Forge `osx-arm64` runtime layer inside the Docker image so code-only rebuilds are fast.
- Pass `--rebuild-image` after modifying `environment.yml`, or `--output <path>` to customize the output path.

### Native Build on macOS (Without Docker)

```bash
conda activate mulimgviewer
python tools/packaging/build_macos_dmg.py \
  --runtime-prefix "$CONDA_PREFIX" \
  --output dist/desktop/MulimgViewer-macOS-arm64.dmg \
  --verify
```
