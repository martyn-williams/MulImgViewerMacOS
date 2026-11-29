# Developer Guide

Set up your environment from the project root following [Installation & Packaging](../resources/install.md). Always verify changes against the repository's sample assets and regression suite before committing.

---

## Codebase Map

Implementation modules live under `src/mulimgviewer/src/`; wxFormBuilder GUI layouts live under `src/mulimgviewer/gui/`.

| Subsystem | Key Files |
| --- | --- |
| Main window, input loaders, canvas events | `main.py`, `data.py`, `__main__.py` |
| macOS 27 Liquid Glass theme, Retina icons & Cocoa chrome | `macos_theme.py`, `settings_panel.py` |
| Video probing, decoding & rolling frame cache | `video_source.py`, `video_decoder.py`, `video_manager.py` |
| Async image pipeline, playback policy & executor | `image_pipeline.py`, `playback_controls.py`, `playback_policy.py`, `pipeline_executor.py` |
| Custom algorithm pipeline, grid layout & cache layout | `custom_pipeline.py`, `render_layout.py`, `cache_layout.py` |
| Background export & PNG/JPG/PDF encoding | `export_controller.py`, `image_encoding.py`, `utils_img.py` |
| Config persistence, writable macOS paths, status bar & index table | `configuration.py`, `utils.py`, `status_bar.py`, `index_table.py` |
| Apple Silicon `.app` & `.dmg` packaging | `tools/packaging/build_macos_dmg.py`, `tools/packaging/self_check.py` |

---

## Modifying the GUI

1. Edit the corresponding `.fbp` project (e.g. `src/mulimgviewer/gui/main_gui.fbp`) in wxFormBuilder.
2. Regenerate Python wrappers with `python tools/generate_gui.py` (use `--check` to verify sync).
3. Preserve all FBP widget attribute names and hierarchy contracts tested by `auto_test_scripts/cases/test_gui_contract.py` and `test_sidebar_layout.py`.
4. Keep styling overrides layered through `src/mulimgviewer/src/macos_theme.py` so Light/Dark Mode and glass density switches update cleanly without breaking widget contracts.

---

## Writing Custom Processing Algorithms

Create `src/mulimgviewer/src/custom_func/<AlgorithmName>/main.py` implementing `process_image(image, *, context)`:

```python
from PIL import ImageFilter

THREAD_SAFE = True

def process_image(image, *, context):
    return image.filter(ImageFilter.GaussianBlur(radius=2))
```

- Input and output are Pillow `Image` objects; caching and exporting are handled by the framework.
- Set `THREAD_SAFE = True` only when concurrent execution is safe.
- Optionally implement `setup()` (returning a reusable context/model) and `process_batch(images, *, context)` for batched GPU/accelerator inference. See `examples/custom_func/GPU Sharpen/` for a full example.

---

## Running the Regression Suite

Install test dependencies and verify `ffmpeg`/`ffprobe` are available:

```bash
conda activate mulimgviewer
python -m pip install -r auto_test_scripts/requirements.txt
python tools/packaging/self_check.py
```

Run the full suite:

```bash
python auto_test_scripts/run_tests.py --strict-skips
```

On headless Linux, wrap with `xvfb-run -a` (and `GDK_BACKEND=x11` on Wayland sessions):

```bash
GDK_BACKEND=x11 xvfb-run -a python auto_test_scripts/run_tests.py --strict-skips
```

Run targeted modules during development:

```bash
python auto_test_scripts/run_tests.py --list
python auto_test_scripts/run_tests.py --module test_gui_contract --module test_export_modes
```

Reports are written to `auto_test_scripts/reports/<timestamp>/` (git-ignored) containing `report.html`, `report.json`, `junit.xml`, `summary.md`, and per-module logs.

---

(desktop-bundle)=
## Building the Apple Silicon `.app` and `.dmg`

Use `tools/packaging/build_macos_dmg.py` to assemble a self-contained `arm64` `MulimgViewer.app` bundle and compressed UDZO `.dmg` installer (`dist/desktop/MulimgViewer-macOS-arm64.dmg`).

### What the Builder Does

1. Generates a Retina macOS 27 squircle `MulimgViewer.icns` (`32px–1024px`) from `src/mulimgviewer/mulimgviewer.png`.
2. Writes `Contents/Info.plist` (`LSArchitecturePriority = [arm64]`, `NSHighResolutionCapable = true`, `NSRequiresAquaSystemAppearance = false`, document type associations) and the `Contents/MacOS/MulimgViewer` launcher (exec'ing `MulimgViewer-bin -> ../Resources/runtime/bin/python3.11`).
3. Stages maintained viewer sources into `Contents/Resources/viewer/` and copies/prunes the `osx-arm64` runtime into `Contents/Resources/runtime/`.
4. Relocates any absolute Mach-O load commands to `@loader_path` / `@rpath`, patches staging prefix strings, verifies **0 non-arm64** and **0 stale-prefix** binaries, and ad-hoc signs every Mach-O binary (`codesign` on macOS or `rcodesign` on Linux).
5. Creates `MulimgViewer-macOS-arm64.dmg` with `MulimgViewer.app`, `/Applications` symlink, and `README - First Launch on macOS.txt`, and (with `--verify`) round-trip verifies the UDIF `koly` trailer, partition table, permissions, symlinks, and Mach-O SHA-256 CodeDirectory signatures.

### Native macOS Build

```bash
python tools/packaging/build_macos_dmg.py \
  --runtime-prefix "$CONDA_PREFIX" \
  --output dist/desktop/MulimgViewer-macOS-arm64.dmg \
  --verify
```

### Linux Cross-Build

Provide an `osx-arm64` Conda-Forge prefix (created via `micromamba create --platform osx-arm64 ...`) and `--tools-dir` containing `rcodesign`, `mkfs.hfsplus`, `hfs_populate`, `hfsplus`, and `dmg`:

```bash
python tools/packaging/build_macos_dmg.py \
  --runtime-prefix /path/to/osx-arm64-env \
  --tools-dir /path/to/dmg-tools \
  --output dist/desktop/MulimgViewer-macOS-arm64.dmg \
  --verify
```
