# Tips & Working with Large Images

## 1. Ensuring Aligned Samples Across Sources

- **Missing tile in one method:** In parallel directory mode, the first source defines the filename index. Verify every compared folder contains matching filenames and extensions, and put your most complete reference folder first.
- **Predictable column ordering:** `Parallel auto` sorts source folder names lexicographically (`1, 10, 2`). Zero-pad dataset folder names (`01, 02, …, 10`) for long-term datasets, or use **Parallel manual** to arrange columns in any order.
- **Shareable review manifests:** Save a UTF-8 `.txt` file next to your data folder with one relative path per line (e.g. `01-Reference/bird.png`) and open it via **Image/Video File List**. Moving the manifest and data folder together preserves every path across machines.

---

(multi-source-picks)=
## 2. Parallel Picking with Multiple Frames per Source

Download the sample archive ([parallel-picks.zip](../media/parallel-picks.zip)), extract it, and open `parallel-picks` (containing `A/` and `B/`, each with `01.png`, `02.png`, `03.png`) using **Parallel auto**:

1. Enable **Multiple frames per source** and disable **Play sources sequentially**.
2. Set **Page** to `2,1` and **Per source** to `1,3`, then press **Cmd+R** / **Ctrl+R**.
3. Right-click `B/02.png` and choose **Select image** (or select it and press **Cmd+S** / **Ctrl+S** with **Content = Selected images**). Both `A/02.png` and `B/02.png` are exported together.

---

## 3. Verifying Multi-Video Timestamps

Pause playback and click each video tile in turn to inspect its exact path and timestamp in the status bar. MulImgViewerMacOS aligns videos by **sampled frame index**: at `Skip frames = 0`, frame 31 is ~1.0s in a 30 FPS video and ~0.5s in a 60 FPS video. For frame-locked event comparison, align clips to a common start frame and frame rate beforehand.

---

## 4. Identical Area Across Multiple Zoom Boxes

Enable the toolbar **Magnifier** tool and drag your first box to establish its dimensions. To inspect a second region with the exact same area, right-click the second spot and choose **Create zoom box here** (make sure **Layout & Display → Magnifiers** has enough grid slots). Left-dragging starts a new box set.

---

## 5. Navigating Oversized Canvases & Estimating Memory

- Press **Cmd+H** / **Ctrl+H** to hide the toolbar and inspector sidebar for distraction-free viewing.
- Pan oversized canvases using two-finger trackpad scroll (hold **Shift** for horizontal scroll) or arrow keys (with **Select individual box** off and focus on the canvas).
- Hover over the first status-bar field after clicking a tile to see source vs stitched dimensions and raw pixel memory estimates (a single `4608 × 2592` RGB frame takes ~34 MiB uncompressed).

---

(native-detail)=
## 6. 1:1 Pixel Comparison Across Ten 4K+ Images

To compare fine details across many ultra-high-resolution outputs (for example, super-resolution baselines) without shrinking pixels:

1. Place one folder per method with identical filenames (or generate a 10-method `4608 × 2592` demo dataset with [make_sr_example.py](../media/make_sr_example.py)):
   ```bash
   python make_sr_example.py "photo.jpg" "sr-comparison"
   ```
2. Open the parent folder in **Parallel auto** (`Video mode` off). Set **Page** `2,5`, **Per source** `1,1`, **Image unit** `2,1`, **Image size** `-1,-1`, and **Display scale** `0.05,0.05`. Check **Image**, **Title**, and **Fit window to image**, then press **Cmd+R** / **Ctrl+R**.
3. Check **Magnifier**, refresh, activate the toolbar **Magnifier** tool, and drag a small box over your region of interest.
4. Uncheck **Image** (keeping **Magnifier** and **Title** checked), set **Display scale** and **Zoom scale** to `1,1` (`Zoom size = -1,-1`), and press **Cmd+R** / **Ctrl+R**. Every tile now displays an exact 1:1 native-resolution crop side by side.

![1:1 native detail comparison across 10 4K+ images](../media/walkthrough-sr-detail.gif)

Inspect the lossless output at 100% zoom: [sr-detail-native.png](../media/sr-detail-native.png).
