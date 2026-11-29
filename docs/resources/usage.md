# Usage Walkthroughs

Before starting a walkthrough, if you already have a customized setup, click **Configuration → Save** to store a snapshot, then **Reset** to start from defaults. You can restore your snapshot anytime via **Configuration → Load**. Apply batch parameter edits with **Cmd+R** / **Ctrl+R**.

---

## 1. Side-by-Side Dual Video Playback

1. Expand **Input & Playback** in the right inspector and check **Video mode**.
2. In the toolbar, choose **Parallel auto**.
3. In **Layout & Display**, set **Page** to `1,2` (1 row, 2 columns) and **Per source** to `1,1`. In **Input & Playback**, uncheck **Multiple frames per source** and **Play sources sequentially**.
4. Click the toolbar folder icon and open `docs/media/example-videos` (containing `Cat.mp4` and `Sunset.mp4`), then press **Cmd+R** / **Ctrl+R**.
5. Click **Next** then **Play** to play forward, or **Previous** then **Play** to play backward. Press **Esc** to pause.

![Parallel video playback](../media/parallel-playback.gif)

---

## 2. Choosing the Right Input Mode

| Toolbar Mode | Image Input | Video Input | Best For |
| --- | --- | --- | --- |
| **Sequential** | Single folder of images | Single video file | Browsing one dataset or inspecting one video |
| **Parallel auto** | Parent folder with source subfolders | Folder containing multiple videos | Side-by-side comparison of matching filenames or synchronized clips |
| **Parallel manual** | Pick source folders one by one | Pick video files one by one | Comparing a subset of sources or controlling column order |
| **Image/Video File List** | TXT or CSV image manifest | TXT or CSV video manifest | Reproducible review lists (relative paths resolve from the manifest directory) |

- **Page** sets the main grid (`rows,cols`); `-1,-1` computes an automatic layout.
- **Multiple frames per source** displays consecutive items from each source (controlled by **Per source**, e.g. `1,3`).
- **Play sources sequentially** walks through each source in sequence instead of aligning them in parallel.

### Comparing Consecutive Video Frames on One Page

With `Cat.mp4` and `Sunset.mp4` loaded, check **Multiple frames per source**, keep **Page** at `1,2`, set **Per source** to `1,3`, **Display scale** to `0.35,0.35`, and **Skip frames** to `0`, then press **Cmd+R** / **Ctrl+R**.

![Consecutive frames per source](../media/walkthrough-frames.gif)

---

(compare-details)=
## 3. Synchronized Detail Magnification

1. Uncheck **Video mode** and open `docs/media/example-images` using **Parallel auto**.
2. In **Layout & Display**, set **Page** to `1,2`, **Image unit** to `3,1`, **Display scale** to `1,1`, and check **Image**, **Magnifier**, **Title**, and **Fit window to image**. Press **Cmd+R** / **Ctrl+R**.
3. Enable the toolbar **Magnifier** tool and drag a rectangle on either image. Both sources display matching boxes and synchronized zoomed crops underneath.

![Synchronized magnifier](../media/walkthrough-magnifier.gif)

---

## 4. Tracing Any Tile Back to Its Source File

With `docs/media/example-images` open (`Page = 1,2`), click the right tile and press **F2** to open the **Index Table**. Click **Go to current ID** in **Visual items** to jump straight to that tile's entry (`02/00.png`), click **Copy original source** to copy its path, or double-click any row to navigate the main window to that page. Switch to **Pages** or **Sources** for alternate views, or export the table to Excel.

![Index table bidirectional lookup](../media/walkthrough-index.gif)

---

(select-export)=
## 5. Parallel Picking & Background Export

Configure **Output folder**, **Content**, **Format**, and scales in **Save Settings**, then click the toolbar Save icon or press **Cmd+S** / **Ctrl+S**. Exports run asynchronously in the background using the settings captured when you triggered Save.

| Content Option | Output Layout |
| --- | --- |
| **Stitch** | Composed page in `composed/`; per-algorithm stitched outputs in `algorithms/<name>/stitch_images/` |
| **Selected images** | Picked originals/results in `algorithms/<name>/select_images/`, grouped by source |
| **Magnifiers** | Zoom crops and boxed frames (skipped automatically in combined modes if no boxes exist) |

**Selection Rules:** Click a tile to target its position, then save **Selected images** (or right-click → **Select image**). In **Parallel auto / manual**, every source exports its matching item at that position (including the in-source offset when **Multiple frames per source** is enabled). In **Sequential**, **File List**, or **Play sources sequentially**, only the clicked item is exported.

![Parallel selection walkthrough](../media/walkthrough-selection.gif)

See {ref}`Save Settings <export-settings>` for quality, PDF compression, and batch pause/resume controls.

---

## 6. Comparing Original Inputs Against Custom Algorithms

1. Uncheck **Video mode** and open `docs/media/example-images/01` in **Sequential** mode.
2. In **Custom Functions**, choose **Gaussian Blur**, check **Selected** and **Show original panel**, set **Algorithms** to `1,2` and **Page** to `1,1`, and press **Cmd+R** / **Ctrl+R**.
3. Enable **Magnifier**, draw a box on a sharp edge, and export with **Stitch** + `png`.

![Algorithm comparison walkthrough](../media/walkthrough-algorithm.gif)

![Exported comparison PNG](../media/paper-comparison.png)

---

## 7. Multi-Level Grid Alignment (Algorithms × Sources × Frames × Zoom Boxes)

All five grid tiers can be configured independently in **Layout & Display**. For example, setting **Algorithms** `2,1`, **Page** `1,2`, **Per source** `1,2`, **Image unit** `3,1`, and **Magnifiers** `1,2` displays two algorithm panels × two video streams × two consecutive frames × two zoom crops on one synchronized page (8 full frames + 16 crops).

![Multi-level grid layout](../media/walkthrough-grid.gif)

---

## 8. Diagnosing Playback Performance

Hover over **Performance & Cache → Power mode** to inspect live **Playback FPS** vs **Supply FPS** (how fast background decoding, algorithms, and stitching supply ready pages):

| Symptom | Recommended Adjustment |
| --- | --- |
| Smooth playback, slower than expected | Lower **Interval (s)** (sets the minimum dwell time per page) |
| Brief pause after jumping deep into a long video | Expected during keyframe seek; reduce preview **Display scale** for faster initial scrubbing |
| Supply FPS consistently lags Playback FPS | Raise **Power mode** (`Balanced` → `Performance` / `Maximum`), or reduce preview scale, active algorithms, or tiles per page |
| Mostly smooth with occasional stalls | Increase **Cache frames** and **Cache multiplier** to prefetch a wider window around the current page |
