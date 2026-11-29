---
hide-toc: true
---

# MulImgViewerMacOS Manual

**Side-by-side image, video, and algorithm comparison redesigned for Apple Silicon and macOS 27 Liquid Glass.**

## Highlights

- **Synchronized Multi-Video & Image Browsing**: Align multiple folders, file lists, or video streams on a single page and step frame by frame in lockstep.
- **macOS 27 Liquid Glass Interface**: Switch between System, Light, and Dark Mode with `Clear`, `Balanced`, or `Tinted` glass density from the **Appearance** menu.
- **Multi-Box Detail Magnifier**: Draw synchronized zoom regions across any number of high-resolution images and compare 1:1 native crops side by side.
- **Parallel Picking & Background Export**: Select a tile to export matching samples across every source, or export stitched comparisons to PNG, JPG, or PDF in the background.
- **Native Apple Silicon Packaging**: Self-contained `arm64` `.app` and `.dmg` installer bundling Python 3.11, wxPython Cocoa, FFmpeg, PyAV, Pillow, and NumPy.

![Parallel video playback in MulImgViewerMacOS](media/parallel-playback.gif)

## Quick Navigation

- [Install & DMG Guide](resources/install.md) — Install `MulimgViewer-macOS-arm64.dmg`, run from source, or build your own `.dmg`
- [Usage Walkthroughs](resources/usage.md) — Step-by-step tutorials for videos, magnifiers, sample picking, and custom algorithms
- [Interface, Appearance & Shortcuts](resources/interface.md) — Toolbar icons, Appearance menu, hotkeys, and trackpad gestures
- [Inspector Settings Reference](resources/settings.md) — Complete guide to every sidebar inspector card
- [Tips & Large Images](resources/large-images.md) — Source alignment, video timestamps, memory budgets, and 1:1 4K+ comparisons

```{toctree}
:maxdepth: 2
:hidden:
:caption: Getting Started

resources/install
resources/usage
```

```{toctree}
:maxdepth: 2
:hidden:
:caption: Reference

resources/interface
resources/settings
resources/large-images
```

```{toctree}
:hidden:
:caption: Development

dev/dev
dev/localization
dev/release
misc/todo
```

```{toctree}
:hidden:
:caption: Project

misc/changelog
misc/acknowledgements
```

```{toctree}
:hidden:
:caption: Languages

languages
```
