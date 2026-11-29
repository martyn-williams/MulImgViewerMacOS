# Interface, Appearance & Shortcuts

## macOS 27 Liquid Glass UI & Appearance Menu

MulImgViewerMacOS adapts automatically to macOS Light and Dark Mode and introduces an **Appearance** menu in the top menu bar:

- **Theme Mode:** `System`, `Light`, or `Dark`
- **Liquid Glass Density:** `Clear`, `Balanced`, or `Tinted`

Changes apply immediately to the floating glass toolbar capsule, Retina monochrome icons, inspector cards, canvas chrome, and auxiliary windows (`About`, `Index Table`, `Path Select`). On macOS, native Cocoa titlebar translucency (`titlebarAppearsTransparent`) and `NSAppearance` synchronize with your selection.

The **Language** menu switches the interface live across 15 languages and persists your choice in your configuration.

| Light Mode | Dark Mode |
| :---: | :---: |
| ![Light Mode Liquid Glass UI](../media/macos27-light.png) | ![Dark Mode Liquid Glass UI](../media/macos27-dark.png) |

---

## Floating Glass Toolbar (Left to Right)

| Control | Function |
| --- | --- |
| **Folder Icon + Mode Selector** | Choose an input mode (`Sequential`, `Parallel auto`, `Parallel manual`, or `Image/Video File List`), then click the folder icon to open sources. Check **Video mode** in **Input & Playback** for videos. |
| **Save Icon** | Export according to **Save Settings** (`Stitch`, `Selected images`, `Magnifiers`, or combinations). To save *configuration presets*, use **Configuration → Save** in the sidebar. |
| **Previous / Play-Pause / Next** | Step one page backward or forward, or toggle continuous playback. Playback follows your most recent step direction; click Play/Pause again or press **Esc** to pause. |
| **Refresh Icon** | Apply pending layout, display, algorithm, and cache changes in one pass. |
| **Page Field / Slider / Total** | Enter a 1-based page number and press **Return**, or scrub with the slider. |
| **Magnifier Icon** | Toggle box-drawing mode (turns macOS Blue when active). Drag on any tile to draw a synchronized zoom region; enable **Layout & Display → Magnifier** and refresh to display zoom crops. |
| **Rotate / Flip Icons** | Enable a transform tool (mutually exclusive with Magnifier), then click a tile to rotate 90° clockwise or flip horizontally. Click the active button again to exit tool mode. |

> **Warning:** Rotate and Flip write back to the underlying image file in image mode using the current save format. Make copies before transforming archival originals. In video mode, transforms apply to cached frames and reset if the cache regenerates.

---

## Menu Commands & Default Shortcuts

On macOS, `Cmd` (`⌘`) works alongside `Ctrl` for application shortcuts. Custom shortcuts loaded from configuration update the labels shown beside menu items.

### File Menu

| Menu Item | Default Shortcut | Purpose |
| --- | --- | --- |
| **Open → Sequential** | `Cmd+E` / `Ctrl+E` | Open a single image directory or video file |
| **Open → Parallel auto** | `Cmd+A` / `Ctrl+A` | Open a parent directory and auto-discover parallel sources |
| **Open → Parallel manual** | `Cmd+M` / `Ctrl+M` | Select multiple sources manually in custom order |
| **Open → Image File List** | `Cmd+F` / `Ctrl+F` | Open a TXT or CSV manifest of image or video paths |
| **Select output path** | `Cmd+O` / `Ctrl+O` | Choose the export destination directory |
| **Save flist / Input flist** | `Cmd+P` / `Cmd+I` | Save or reload a `Parallel manual` folder list (`input_flist_parallel_manual.txt`) |

### Edit & Help Menus

| Command | Default Shortcut | Purpose |
| --- | --- | --- |
| **Next / Last** | `Cmd+N` / `Cmd+L` | Advance to next or previous page |
| **Save / Refresh / Hidden** | `Cmd+S` / `Cmd+R` / `Cmd+H` | Export, apply pending edits, or toggle toolbar + inspector visibility |
| **Pause / Cancel saving** | `Esc` / **Edit → Cancel saving** | `Esc` pauses active playback and/or batch export; use **Cancel saving** to abort a paused batch export |
| **Pan Canvas / Nudge Box** | Arrow keys | Pan a canvas larger than the viewport, or nudge the selected zoom box in **Select individual box** mode |
| **Delete box** | `Delete` | Remove the selected zoom box (or all boxes when **Select individual box** is off) |
| **Index table / About** | `F2` / `F1` | Open the bidirectional Index Table or About window |

---

## Trackpad, Mouse & Context Menu

- **Scroll / Pan:** Two-finger trackpad scroll (or mouse wheel) scrolls vertically; hold **Shift** while scrolling to pan horizontally.
- **Zoom Display Scale:** When the toolbar **Magnifier** tool is active, hold **Cmd** or **Ctrl** while scrolling to adjust **Display scale** and refresh.
- **Right-Click Context Menu:** Refresh, step pages, export, pick the clicked tile (**Select image**), add another same-size zoom box (**Create zoom box here**), clear boxes, or **Inject title** when a **Rename** label is entered.

---

## Status Bar

Click any tile in the canvas and read the status bar from left to right:

1. **Mode & Runtime State** (hover to inspect source vs stitched canvas resolution and pixel memory estimate)
2. **Page, In-Source Position & Selected Box**
3. **Input Mode, Active Source Path & Video Timestamp**
4. **Output Directory or Live Export Progress**

Hover over truncated paths to read them in full, or press **F2** to open the Index Table and copy paths directly.
