# Inspector Settings Reference

The right sidebar organizes all parameters into collapsible macOS 27 Liquid Glass cards. Use **Expand all / Collapse all** to toggle every card at once, drag the vertical splitter to resize the inspector, and press **Cmd+R** / **Ctrl+R** to apply pending layout, algorithm, or cache changes.

---

## Input & Playback

Controls media type, playback cadence, and source traversal order.

![Input & Playback inspector](../media/input-window.png)

| Control | Description |
| --- | --- |
| **Video mode** | Enable before opening video folders/files; disable for image datasets. |
| **Interval (s)** | Minimum delay between page steps during playback (e.g. `1.0` = at most 1 page/sec). |
| **Skip frames** | Number of frames skipped between sampled video frames (`0` = every frame, `1` = every other frame). |
| **Multiple frames per source** | Show consecutive items per source on one page (sized by **Layout & Display → Per source**). |
| **Play sources sequentially** | Walk through sources one after another instead of aligning them side by side (mutually exclusive with **Multiple frames per source**). |

---

## Performance & Cache

Controls concurrency budgets and the two-tier rolling cache (`~/Library/Caches/MulimgViewer/cache_frames` on macOS).

![Performance & Cache inspector](../media/performance-window.png)

- **Power mode:** Choose `Eco`, `Balanced`, `Performance`, or `Maximum` to adjust CPU/memory budgets. Hover over the control during playback to inspect live playback FPS, supply FPS, CPU/memory usage, and active tasks.
- **Cache frames / Cache multiplier:** Integers ≥ 1. **Cache frames** defines the priority inner radius around the current page; multiplying by **Cache multiplier** sets the outer prefetch radius.
- **Cache format:** `jpg` (smaller disk footprint), `png` (lossless frame cache), or `auto` (selects PNG automatically when exporting PNG/PDF at ≥ 1× output scale). Uncheck **Use saved JPG quality** to customize **Cache JPG quality** independently.

---

## Layout & Display

Defines the five-tier canvas grid, gaps, visibility toggles, and display scaling.

![Layout & Display inspector](../media/layout-window.png)

Grid fields take `rows,cols`; check **Vertical** beside any grid to fill column-first instead of row-first.

| Grid Tier | Controls | Example |
| --- | --- | --- |
| **Algorithms** | Outer grid of algorithm panels | `2,1` stacks original above one algorithm |
| **Page** | Main source grid per page | `1,2` side-by-side; `-1,-1` auto-fit |
| **Per source** | Consecutive items inside each source | `1,3` with **Multiple frames per source** |
| **Image unit** | Sub-cells within one item (image, magnifier, title) | `3,1` vertical stack |
| **Magnifiers** | Sub-grid for multiple zoom boxes | `1,2` two crops side by side |

- **Gaps (X,Y for each level):** Five `x,y` pixel gap pairs corresponding to the five grid tiers above.
- **Visibility & Modes:** Toggle **Image**, **Magnifier**, **Title**, **Split image into units**, **Shared title**, **Fit window to image**, **Size mode** (`resize`, `crop`, `fill`), and **Zoom interpolation**.
- **Display scale / Zoom scale / Image size / Zoom size:** Preview scale factors and target pixel dimensions (`-1,-1` = automatic). Check **Keep zoom size** to lock magnifier dimensions.

---

## Custom Functions

Run Python/Pillow image-processing plugins alongside original inputs.

![Custom Functions inspector](../media/custom-window.png)

- Select a plugin from the dropdown, check **Selected** (or **All algorithms**) and **Show original panel**, allocate grid slots in **Layout & Display → Algorithms**, and press **Cmd+R** / **Ctrl+R**.
- Enter a name in **Add function (Enter)** to scaffold a new plugin template; click **Remove** to delete the selected custom plugin. See [Developer Guide](../dev/dev.md) for the plugin API.

---

## Magnifier & Boxes

Configures zoom box overlays and crop placement (requires **Layout & Display → Magnifier**).

![Magnifier & Boxes inspector](../media/magnifier-window.png)

- **Boxes on images / Boxes on magnifiers:** Independently toggle borders on main images and zoomed crops.
- **Line widths:** Border thicknesses for main image boxes and magnifier boxes.
- **Position & Magnifier fit:** Choose overlay/attached placement (e.g. `middle bottom`) and equal-width, equal-height, or equal-box fitting.
- **Select individual box:** Click an existing box to nudge it with arrow keys or delete it with `Delete`.

---

## Titles

Configures per-tile labels (requires **Layout & Display → Title**).

![Titles inspector](../media/title-window.png)

- **Auto title:** Automatically labels tiles from source directory or filename.
- **Manual components:** Uncheck **Auto title** to combine **Parent**, **Prefix**, **Name**, **Suffix**, or **EXIF** metadata.
- **Appearance:** Toggle **Below**, set **Alignment**, **Font size**, and **Font** (fast curated macOS + bundled font picker).
- **Per-Tile Rename:** Type custom text beside **Rename**, right-click a tile → **Inject title**, and enable **Rename**.

---

(export-settings)=
## Save Settings

Controls asynchronous export destination, contents, encoding, and output resolution.

![Save Settings inspector](../media/save-window.png)

1. Click **Browse…** beside **Output folder** to select a destination.
2. Choose **Content**: `Stitch`, `Selected images`, `Magnifiers`, or multi-output combinations.
3. Choose **Format** (`jpg`, `png`, or `pdf`) and tune **JPG quality**, **PNG compression** (`Fast`, `Balanced`, `Smaller file`), or **PDF compression** (`Lossless`, `Compact (JPG)`).
4. Set **Output scale** and **Zoom output scale** independently from preview scales (`1,1` exports full configured resolution).
5. Check **Save all pages** for batch export. Press **Esc** to pause and click Save again to resume; choose **Edit → Cancel saving** to abort. **Move files** applies to image mode only.

> **Tip for lossless video exports:** Set **Performance & Cache → Cache format** to `png`, press **Cmd+R** / **Ctrl+R**, set **Output scale** to `1,1`, and export as `png` or `Lossless` PDF.

---

## Colour & Transparency

![Colour & Transparency inspector](../media/colour-window.png)

- Customize **Box** (uncheck **Automatic box colour** first), **Gap**, and **Font** colors.
- Adjust **Background opacity** and **Image opacity** (`0` = transparent, `255` = opaque). Export as `png` to preserve alpha transparency; `jpg` composites transparent areas onto the **Gap** color.

---

## Configuration

Persists presets in `~/Library/Application Support/MulimgViewer/configs` (macOS) or the local `configs/` folder (source runs).

![Configuration inspector](../media/configuration-window.png)

| Button | Behavior |
| --- | --- |
| **Save** | Stores a reusable configuration snapshot (including layout, export settings, Appearance theme/glass density, sidebar collapse state, and sidebar width). |
| **Load** | Restores your last manually saved snapshot. |
| **Reset** | Restores factory defaults without deleting your saved snapshot. |

Closing the app cleanly also saves your active session automatically for the next launch.
