"""Build an installable Apple Silicon (arm64) macOS .app bundle and .dmg installer.

Supports both:
- Native macOS builds (using ``codesign`` and ``hdiutil``).
- Cross-platform Linux builds from a Conda-Forge ``osx-arm64`` runtime prefix
  (using ``rcodesign``, ``mkfs.hfsplus``, ``hfs_populate``, and ``dmg``).
"""

from __future__ import annotations

import argparse
import concurrent.futures
import io
import math
import os
import plistlib
import re
import shutil
import stat
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_TARGET_PREFIX = "/Applications/MulimgViewer.app/Contents/Resources/runtime"
MH_MAGIC_64 = 0xFEEDFACF
CPU_TYPE_ARM64 = 0x0100000C
LC_LOAD_DYLIB = 0xC
LC_ID_DYLIB = 0xD
LC_LOAD_WEAK_DYLIB = 0x80000018
LC_REEXPORT_DYLIB = 0x8000001F
LC_RPATH = 0x8000001C

PRUNE_TOP_DIRS = {
    "include",
    "conda-meta",
    "python.app",
}
PRUNE_LIB_DIRS = {
    "pkgconfig",
    "cmake",
}
PRUNE_SHARE_DIRS = {
    "doc",
    "man",
    "info",
    "gir-1.0",
    "gtk-doc",
    "aclocal",
    "bakefile",
}
PRUNE_PY_SUBDIRS = {
    "test",
    "idlelib",
    "turtledemo",
    "tkinter/test",
}


def read_app_version() -> str:
    version_file = ROOT / "src/mulimgviewer/release_version.py"
    text = version_file.read_text(encoding="utf-8")
    match = re.search(r'__version__\s*=\s*"([^"]+)"', text)
    if not match:
        raise RuntimeError(f"Could not parse __version__ from {version_file}")
    return match.group(1)


def _squircle_mask(size: int, margin_ratio: float = 0.085, power: float = 4.6):
    """Create a smooth supersampled macOS squircle alpha mask."""
    from PIL import Image
    import numpy as np

    scale = 2
    hi = size * scale
    half = hi / 2.0
    radius = half * (1.0 - margin_ratio * 2.0)
    coords = (np.abs((np.arange(hi, dtype=np.float32) + 0.5) - half) / radius) ** power
    val = coords[:, None] + coords[None, :]
    alpha = np.clip((1.04 - val) / 0.08, 0.0, 1.0)
    mask = Image.fromarray((alpha * 255.0 + 0.5).astype(np.uint8), mode="L")
    return mask.resize((size, size), Image.Resampling.LANCZOS)


def render_macos_icon_png(source_png: Path, size: int) -> bytes:
    """Render a macOS 27 Liquid Glass squircle icon PNG at the requested pixel size."""
    from PIL import Image, ImageChops, ImageDraw, ImageFilter

    base = Image.open(source_png).convert("RGBA")
    canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    mask = _squircle_mask(size)

    # Subtle ambient drop shadow under the squircle
    shadow_alpha = mask.point(lambda a: int(a * 0.28))
    shadow = Image.new("RGBA", (size, size), (12, 18, 32, 0))
    shadow.putalpha(shadow_alpha)
    shadow = shadow.filter(ImageFilter.GaussianBlur(radius=max(1.0, size * 0.025)))
    canvas.alpha_composite(shadow, (0, max(1, int(round(size * 0.018)))))

    # Frosted Liquid Glass backing plate (soft off-white to cool slate gradient)
    bg = Image.new("RGBA", (size, size), (246, 249, 255, 255))
    bg_draw = ImageDraw.Draw(bg)
    for y in range(size):
        t = y / max(1, size - 1)
        r = int(round(250 - 14 * t))
        g = int(round(252 - 12 * t))
        b = int(round(255 - 6 * t))
        bg_draw.line([(0, y), (size, y)], fill=(r, g, b, 255))

    # Centered artwork inside squircle
    inner = int(round(size * 0.72))
    art = base.resize((inner, inner), Image.Resampling.LANCZOS)
    offset = (size - inner) // 2
    bg.alpha_composite(art, (offset, offset))

    # Top specular Liquid Glass sheen
    sheen = Image.new("RGBA", (size, size), (255, 255, 255, 0))
    sheen_draw = ImageDraw.Draw(sheen)
    for y in range(int(size * 0.48)):
        t = 1.0 - (y / max(1, size * 0.48))
        alpha = int(round(58 * (t ** 2.1)))
        if alpha > 0:
            sheen_draw.line([(0, y), (size, y)], fill=(255, 255, 255, alpha))
    bg = Image.alpha_composite(bg, sheen)

    # Crisp glass rim highlight along squircle border
    inner_mask = _squircle_mask(size, margin_ratio=0.085 + 0.012)
    rim_mask = ImageChops.subtract(mask, inner_mask)
    rim = Image.new("RGBA", (size, size), (255, 255, 255, 0))
    rim.putalpha(rim_mask.point(lambda a: int(a * 0.78)))
    bg = Image.alpha_composite(bg, rim)

    # Apply final squircle alpha clip
    bg.putalpha(mask)
    canvas.alpha_composite(bg)

    buf = io.BytesIO()
    canvas.save(buf, format="PNG", optimize=True)
    return buf.getvalue()


def generate_icns(source_png: Path, out_icns: Path) -> None:
    """Pack a multi-resolution Retina Apple .icns file using PNG icon chunks."""
    # Standard modern macOS ICNS PNG chunk types
    chunk_specs = [
        (b"ic11", 32),    # 16x16@2x
        (b"ic12", 64),    # 32x32@2x
        (b"ic07", 128),   # 128x128
        (b"ic13", 256),   # 128x128@2x
        (b"ic08", 256),   # 256x256
        (b"ic14", 512),   # 256x256@2x
        (b"ic09", 512),   # 512x512
        (b"ic10", 1024),  # 512x512@2x
    ]
    png_cache: dict[int, bytes] = {}
    chunks = []
    for chunk_type, size in chunk_specs:
        if size not in png_cache:
            png_cache[size] = render_macos_icon_png(source_png, size)
        payload = png_cache[size]
        chunks.append(chunk_type + struct.pack(">I", len(payload) + 8) + payload)
    body = b"".join(chunks)
    out_icns.parent.mkdir(parents=True, exist_ok=True)
    out_icns.write_bytes(b"icns" + struct.pack(">I", len(body) + 8) + body)


def write_info_plist(plist_path: Path, version: str) -> None:
    """Write Contents/Info.plist tailored for Apple Silicon & macOS 27."""
    info = {
        "CFBundleDevelopmentRegion": "en",
        "CFBundleDisplayName": "MulimgViewer",
        "CFBundleExecutable": "MulimgViewer",
        "CFBundleIconFile": "MulimgViewer.icns",
        "CFBundleIdentifier": "com.nachifur.mulimgviewer",
        "CFBundleInfoDictionaryVersion": "6.0",
        "CFBundleName": "MulimgViewer",
        "CFBundlePackageType": "APPL",
        "CFBundleShortVersionString": version,
        "CFBundleVersion": version,
        "LSApplicationCategoryType": "public.app-category.graphics-design",
        "LSArchitecturePriority": ["arm64"],
        "LSMinimumSystemVersion": "12.0",
        "NSHighResolutionCapable": True,
        "NSHumanReadableCopyright": "Copyright © nachifur. Licensed under GNU GPL v3.",
        "NSPrincipalClass": "NSApplication",
        "NSRequiresAquaSystemAppearance": False,
        "NSSupportsAutomaticGraphicsSwitching": True,
        "CFBundleDocumentTypes": [
            {
                "CFBundleTypeName": "Image Document",
                "CFBundleTypeRole": "Viewer",
                "LSItemContentTypes": [
                    "public.image",
                    "public.png",
                    "public.jpeg",
                    "public.tiff",
                    "com.microsoft.bmp",
                    "com.compuserve.gif",
                    "org.webmproject.webp",
                    "public.heic",
                ],
            },
            {
                "CFBundleTypeName": "Video Document",
                "CFBundleTypeRole": "Viewer",
                "LSItemContentTypes": [
                    "public.movie",
                    "public.mpeg-4",
                    "com.apple.quicktime-movie",
                    "public.avi",
                    "org.matroska.mkv",
                    "org.webmproject.webm",
                ],
            },
            {
                "CFBundleTypeName": "Folder",
                "CFBundleTypeRole": "Viewer",
                "LSItemContentTypes": ["public.folder"],
            },
        ],
    }
    plist_path.parent.mkdir(parents=True, exist_ok=True)
    with plist_path.open("wb") as f:
        plistlib.dump(info, f, fmt=plistlib.FMT_XML, sort_keys=False)


def write_launcher_script(launcher_path: Path) -> None:
    """Write Contents/MacOS/MulimgViewer launcher script."""
    script = """#!/bin/bash
set -euo pipefail

MACOS_DIR="$(cd "$(dirname "$0")" && pwd -P)"
CONTENTS_DIR="$(cd "$MACOS_DIR/.." && pwd -P)"
RUNTIME="$CONTENTS_DIR/Resources/runtime"
VIEWER="$CONTENTS_DIR/Resources/viewer"

unset CONDA_PREFIX CONDA_DEFAULT_ENV CONDA_SHLVL
export PYTHONHOME="$RUNTIME"
export PYTHONEXECUTABLE="$RUNTIME/bin/python3.11"
export PYTHONPATH="$VIEWER"
export PYTHONNOUSERSITE=1
export PATH="$RUNTIME/bin:/usr/bin:/bin:/usr/sbin:/sbin"
export DYLD_FALLBACK_LIBRARY_PATH="$RUNTIME/lib"
export FFMPEG_BINARY="$RUNTIME/bin/ffmpeg"
export FFPROBE_BINARY="$RUNTIME/bin/ffprobe"
if [ -f "$RUNTIME/ssl/cacert.pem" ]; then
    export SSL_CERT_FILE="$RUNTIME/ssl/cacert.pem"
    export REQUESTS_CA_BUNDLE="$RUNTIME/ssl/cacert.pem"
fi
if [ -d "$RUNTIME/etc/fonts" ]; then
    export FONTCONFIG_PATH="$RUNTIME/etc/fonts"
fi

APP_SUPPORT_DIR="$HOME/Library/Application Support/MulimgViewer"
CACHE_ROOT_DIR="$HOME/Library/Caches/MulimgViewer"
export MULIMGVIEWER_CONFIG_DIR="$APP_SUPPORT_DIR/configs"
export MULIMGVIEWER_CACHE_DIR="$CACHE_ROOT_DIR/cache_frames"
mkdir -p "$MULIMGVIEWER_CONFIG_DIR" "$MULIMGVIEWER_CACHE_DIR"

cd "$CACHE_ROOT_DIR"

if [ "${1:-}" = "--self-check" ]; then
    exec "$MACOS_DIR/MulimgViewer-bin" "$VIEWER/self_check.py"
fi

exec "$MACOS_DIR/MulimgViewer-bin" "$VIEWER/MulimgViewer.py" "$@"
"""
    launcher_path.parent.mkdir(parents=True, exist_ok=True)
    launcher_path.write_text(script, encoding="utf-8", newline="\n")
    launcher_path.chmod(0o755)


def stage_viewer_sources(viewer_dir: Path) -> int:
    """Copy maintained MulimgViewer runtime sources into Contents/Resources/viewer."""
    viewer_dir.mkdir(parents=True, exist_ok=True)
    src_root = ROOT / "src/mulimgviewer"
    allowed_suffixes = {".py", ".json", ".png", ".svg", ".ttf", ".ttc"}
    excluded_names = {"session_config.json", "userdef_config.json", ".DS_Store"}
    excluded_dirs = {"__pycache__", ".pytest_cache", "cache_frames", "reports"}

    count = 0
    for dirpath, dirnames, filenames in os.walk(src_root):
        dirnames[:] = sorted(d for d in dirnames if d not in excluded_dirs and not d.startswith("."))
        for fname in sorted(filenames):
            if fname in excluded_names or fname.startswith("._"):
                continue
            src_path = Path(dirpath) / fname
            if src_path.suffix.lower() not in allowed_suffixes:
                continue
            rel = src_path.relative_to(ROOT)
            dst_path = viewer_dir / rel
            dst_path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src_path, dst_path)
            count += 1

    for extra in ("LICENSE", "MulimgViewer.py"):
        shutil.copy2(ROOT / extra, viewer_dir / extra)
        count += 1
    shutil.copy2(ROOT / "tools/packaging/self_check.py", viewer_dir / "self_check.py")
    count += 1
    return count


def copy_and_prune_runtime(src_runtime: Path, dst_runtime: Path) -> None:
    """Copy the osx-arm64 runtime into dst_runtime, pruning non-runtime build bloat."""
    dst_runtime.mkdir(parents=True, exist_ok=True)

    for dirpath, dirnames, filenames in os.walk(src_runtime, followlinks=False):
        rel_dir = Path(dirpath).relative_to(src_runtime)
        rel_parts = rel_dir.parts

        # Filter subdirectories in place
        kept_dirs = []
        for d in sorted(dirnames):
            if d == "__pycache__":
                continue
            full_d = Path(dirpath) / d
            if not rel_parts and d in PRUNE_TOP_DIRS:
                continue
            if rel_parts == ("lib",) and d in PRUNE_LIB_DIRS:
                continue
            if rel_parts == ("share",) and d in PRUNE_SHARE_DIRS:
                continue
            sub_rel = (rel_dir / d).as_posix()
            if any(sub_rel == f"lib/python3.11/{p}" for p in PRUNE_PY_SUBDIRS):
                continue

            dst_d = dst_runtime / rel_dir / d
            if full_d.is_symlink():
                dst_d.parent.mkdir(parents=True, exist_ok=True)
                os.symlink(os.readlink(full_d), dst_d)
            else:
                dst_d.mkdir(parents=True, exist_ok=True)
                kept_dirs.append(d)
        dirnames[:] = kept_dirs

        for fname in sorted(filenames):
            if fname.endswith((".pyc", ".pyo", ".a")):
                continue
            src_f = Path(dirpath) / fname
            dst_f = dst_runtime / rel_dir / fname
            dst_f.parent.mkdir(parents=True, exist_ok=True)
            if src_f.is_symlink():
                os.symlink(os.readlink(src_f), dst_f)
            else:
                shutil.copy2(src_f, dst_f)


def is_macho_64(path: Path) -> bool:
    try:
        with path.open("rb") as f:
            magic = f.read(4)
        return len(magic) == 4 and struct.unpack("<I", magic)[0] == MH_MAGIC_64
    except OSError:
        return False


def patch_macho_load_commands_and_prefix(
    runtime_dir: Path,
    old_prefix: str,
    new_prefix: str,
) -> tuple[list[Path], int, int]:
    """Relocate Mach-O load commands and embedded staging prefix strings in-place.

    Returns ``(all_macho_paths, patched_load_cmd_count, patched_binary_prefix_count)``.
    """
    old_bytes = old_prefix.encode("utf-8")
    new_bytes = new_prefix.encode("utf-8")
    if len(new_bytes) > len(old_bytes):
        raise ValueError(
            f"Target prefix ({len(new_bytes)} bytes) is longer than staging prefix ({len(old_bytes)} bytes)"
        )

    macho_files: list[Path] = []
    patched_cmds = 0
    patched_bins = 0
    patched_texts = 0

    for dirpath, _, filenames in os.walk(runtime_dir):
        for fname in sorted(filenames):
            p = Path(dirpath) / fname
            if p.is_symlink() or not p.is_file():
                continue

            if is_macho_64(p):
                macho_files.append(p)
                data = bytearray(p.read_bytes())
                modified = False

                # 1. Patch Mach-O LC_LOAD_DYLIB / LC_ID_DYLIB / LC_RPATH entries pointing outside system
                cputype, _, _, ncmds, sizeofcmds, _, _ = struct.unpack_from("<IIIIIII", data, 4)
                if cputype != CPU_TYPE_ARM64:
                    raise RuntimeError(f"Non-arm64 Mach-O found: {p} (cputype=0x{cputype:x})")

                off = 32
                for _ in range(ncmds):
                    cmd, cmdsize = struct.unpack_from("<II", data, off)
                    if cmd in (LC_LOAD_DYLIB, LC_ID_DYLIB, LC_LOAD_WEAK_DYLIB, LC_REEXPORT_DYLIB, LC_RPATH):
                        str_off = struct.unpack_from("<I", data, off + 8)[0]
                        raw_slice = bytes(data[off + str_off : off + cmdsize])
                        nul_idx = raw_slice.find(b"\x00")
                        cur_str = (raw_slice[:nul_idx] if nul_idx != -1 else raw_slice).decode("utf-8", "replace")
                        replacement = None
                        if old_prefix in cur_str:
                            # Same-directory lib/ dylib -> @loader_path/<name>, else @rpath/<name>
                            basename = os.path.basename(cur_str)
                            if (p.parent / basename).exists():
                                replacement = f"@loader_path/{basename}"
                            else:
                                replacement = f"@rpath/{basename}"
                        elif cur_str.startswith("/") and not cur_str.startswith(("/usr/lib/", "/System/Library/")):
                            basename = os.path.basename(cur_str)
                            replacement = f"@rpath/{basename}"

                        if replacement is not None:
                            rep_bytes = replacement.encode("utf-8")
                            max_len = cmdsize - str_off - 1
                            if len(rep_bytes) > max_len:
                                raise RuntimeError(f"Replacement {replacement!r} does not fit in {p}")
                            data[off + str_off : off + cmdsize] = rep_bytes + b"\x00" * (cmdsize - str_off - len(rep_bytes))
                            modified = True
                            patched_cmds += 1
                    off += cmdsize

                # 2. Patch embedded staging prefix strings in raw bytes (null-padded to preserve offsets)
                if old_bytes in data:
                    idx = 0
                    while True:
                        pos = data.find(old_bytes, idx)
                        if pos == -1:
                            break
                        # Find end of C-string if null-terminated within reasonable length
                        end_nul = data.find(b"\x00", pos + len(old_bytes), pos + 4096)
                        if end_nul != -1:
                            chunk = bytes(data[pos:end_nul])
                            new_chunk = chunk.replace(old_bytes, new_bytes)
                            pad_len = len(chunk) - len(new_chunk)
                            data[pos:end_nul] = new_chunk + (b"\x00" * pad_len)
                            idx = end_nul + 1
                        else:
                            # Fallback: replace prefix bytes and null-pad difference
                            pad_len = len(old_bytes) - len(new_bytes)
                            data[pos : pos + len(old_bytes)] = new_bytes + (b"\x00" * pad_len)
                            idx = pos + len(old_bytes)
                    modified = True
                    patched_bins += 1

                if modified:
                    # Ensure writable before writing
                    mode = p.stat().st_mode
                    if not (mode & stat.S_IWUSR):
                        p.chmod(mode | stat.S_IWUSR)
                    p.write_bytes(data)
            else:
                # Patch text files containing the staging prefix
                try:
                    raw = p.read_bytes()
                except OSError:
                    continue
                if old_bytes in raw and b"\x00" not in raw[:8192]:
                    new_raw = raw.replace(old_bytes, new_bytes)
                    mode = p.stat().st_mode
                    if not (mode & stat.S_IWUSR):
                        p.chmod(mode | stat.S_IWUSR)
                    p.write_bytes(new_raw)
                    patched_texts += 1

    print(
        f"Relocated runtime: {len(macho_files)} arm64 Mach-O binaries, "
        f"{patched_cmds} load cmds fixed, {patched_bins} binaries prefix-patched, "
        f"{patched_texts} text files prefix-patched.",
        flush=True,
    )
    return macho_files, patched_cmds, patched_bins


def sign_macho_binaries(macho_files: list[Path], rcodesign_bin: Path | None) -> None:
    """Ad-hoc sign every Mach-O binary so Apple Silicon AMFI accepts them."""
    if sys.platform == "darwin":
        def _sign_one(path: Path) -> None:
            subprocess.run(
                ["codesign", "--force", "--sign", "-", str(path)],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.PIPE,
            )
    else:
        if rcodesign_bin is None or not rcodesign_bin.is_file():
            raise RuntimeError("rcodesign binary is required for Linux cross-signing.")

        def _sign_one(path: Path) -> None:
            mode = path.stat().st_mode
            if not (mode & stat.S_IWUSR):
                path.chmod(mode | stat.S_IWUSR)
            res = subprocess.run(
                [str(rcodesign_bin), "sign", str(path)],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
            )
            if res.returncode != 0:
                raise RuntimeError(f"rcodesign sign failed for {path}:\n{res.stderr}\n{res.stdout}")

    workers = min(8, max(2, (os.cpu_count() or 4)))
    print(f"Ad-hoc signing {len(macho_files)} arm64 Mach-O binaries using {workers} threads...", flush=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
        futs = [pool.submit(_sign_one, p) for p in macho_files]
        done = 0
        for fut in concurrent.futures.as_completed(futs):
            fut.result()
            done += 1
            if done % 150 == 0 or done == len(macho_files):
                print(f"  signed {done}/{len(macho_files)} Mach-O binaries", flush=True)


def write_dmg_readme(readme_path: Path, version: str) -> None:
    text = f"""MulimgViewer {version} — Apple Silicon (macOS 27 / macOS 12+)
===========================================================

Installation
------------
1. Drag "MulimgViewer.app" into the "Applications" folder shortcut in this window.
2. Eject the "MulimgViewer" disk image.

First Launch on macOS (Gatekeeper Notice)
-----------------------------------------
This build is native Apple Silicon (arm64) and ad-hoc signed rather than Apple
Developer ID notarized. On first launch, macOS Gatekeeper may show a warning
about an unidentified developer.

To open MulimgViewer cleanly:
  Option A (Finder):
    1. Open /Applications in Finder.
    2. Control-click (or Right-click) "MulimgViewer.app" and choose "Open".
    3. Click "Open" (or go to System Settings -> Privacy & Security -> "Open Anyway").

  Option B (Terminal — clears the download quarantine attribute):
    xattr -cr /Applications/MulimgViewer.app
    open /Applications/MulimgViewer.app

macOS 27 Liquid Glass UI
------------------------
Use the "Appearance" menu in the menu bar to switch between:
  - System / Light / Dark Mode
  - Liquid Glass Density: Clear, Balanced, or Tinted

User Data Locations
-------------------
- Settings & custom configs: ~/Library/Application Support/MulimgViewer/configs
- Video frame cache:         ~/Library/Caches/MulimgViewer/cache_frames
"""
    readme_path.write_text(text, encoding="utf-8", newline="\n")


def compute_tree_bytes(root: Path) -> tuple[int, int]:
    """Compute total apparent bytes and entry count under root."""
    total_bytes = 0
    entries = 0
    for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
        entries += 1 + len(dirnames) + len(filenames)
        for name in filenames:
            p = Path(dirpath) / name
            try:
                st = p.lstat()
                if stat.S_ISREG(st.st_mode):
                    # Round up to 4 KiB HFS+ allocation block
                    total_bytes += ((st.st_size + 4095) // 4096) * 4096
                elif stat.S_ISLNK(st.st_mode):
                    total_bytes += 4096
            except OSError:
                pass
    return total_bytes, entries


def build_dmg_from_stage(
    dmg_stage: Path,
    output_dmg: Path,
    volume_name: str,
    tools_dir: Path | None,
) -> None:
    """Create a compressed macOS UDZO .dmg from dmg_stage."""
    output_dmg.parent.mkdir(parents=True, exist_ok=True)
    if sys.platform == "darwin":
        if output_dmg.exists():
            output_dmg.unlink()
        subprocess.run(
            [
                "hdiutil",
                "create",
                "-volname",
                volume_name,
                "-srcfolder",
                str(dmg_stage),
                "-ov",
                "-format",
                "UDZO",
                str(output_dmg),
            ],
            check=True,
        )
        return

    if tools_dir is None:
        raise RuntimeError("--tools-dir is required for Linux DMG creation.")
    mkfs = tools_dir / "mkfs.hfsplus"
    hfs_populate = tools_dir / "hfs_populate"
    dmg_tool = tools_dir / "dmg"
    for tool in (mkfs, hfs_populate, dmg_tool):
        if not tool.is_file():
            raise RuntimeError(f"Required Linux DMG tool missing: {tool}")

    data_bytes, entries = compute_tree_bytes(dmg_stage)
    # HFS+ catalog + extents + journal + 25% headroom
    hfs_bytes = max(64 * 1024 * 1024, int(data_bytes * 1.28) + entries * 4096 + 32 * 1024 * 1024)
    # Align to 1 MiB
    hfs_mb = int(math.ceil(hfs_bytes / (1024 * 1024)))
    print(
        f"Creating {hfs_mb} MiB HFS+ image for {entries} entries "
        f"({data_bytes / (1024 * 1024):.1f} MiB allocated payload)...",
        flush=True,
    )

    with tempfile.TemporaryDirectory(prefix="miv-dmg-raw-") as tmp:
        raw_hfs = Path(tmp) / "MulimgViewer.hfs"
        tmp_dmg = Path(tmp) / output_dmg.name
        with raw_hfs.open("wb") as f:
            f.truncate(hfs_mb * 1024 * 1024)
        subprocess.run([str(mkfs), "-v", volume_name, str(raw_hfs)], check=True)
        subprocess.run([str(hfs_populate), str(raw_hfs), str(dmg_stage)], check=True)
        print("Compressing HFS+ volume into Apple UDZO .dmg...", flush=True)
        subprocess.run([str(dmg_tool), "build", str(raw_hfs), str(tmp_dmg)], check=True)
        shutil.copyfile(tmp_dmg, output_dmg)


def verify_dmg(output_dmg: Path, tools_dir: Path | None, old_prefix: str | None = None) -> None:
    """Verify the built .dmg trailer, HFS+ contents, permissions, symlinks, and Mach-O signatures."""
    size_mb = output_dmg.stat().st_size / (1024 * 1024)
    print(f"\n=== Verifying {output_dmg} ({size_mb:.2f} MiB) ===", flush=True)

    # 1. Verify UDIF koly trailer (last 512 bytes start with b"koly")
    with output_dmg.open("rb") as f:
        f.seek(-512, os.SEEK_END)
        koly = f.read(512)
    if koly[:4] != b"koly":
        raise RuntimeError(f"Invalid UDIF DMG: missing 'koly' trailer (got {koly[:4]!r})")
    print("  [OK] Valid Apple UDIF 'koly' trailer", flush=True)

    if sys.platform == "darwin":
        subprocess.run(["hdiutil", "verify", str(output_dmg)], check=True)
        print("  [OK] hdiutil verify passed", flush=True)
        return

    assert tools_dir is not None
    dmg_tool = tools_dir / "dmg"
    hfsplus = tools_dir / "hfsplus"
    rcodesign = tools_dir / "rcodesign"

    with tempfile.TemporaryDirectory(prefix="miv-dmg-verify-") as tmp:
        extracted_hfs = Path(tmp) / "extracted.hfs"
        subprocess.run([str(dmg_tool), "extract", str(output_dmg), str(extracted_hfs)], check=True)
        print(f"  [OK] UDZO round-trip extraction succeeded ({extracted_hfs.stat().st_size / (1024 * 1024):.1f} MiB HFS+)", flush=True)

        root_ls = subprocess.check_output([str(hfsplus), str(extracted_hfs), "ls", "/"], text=True)
        for required in ("MulimgViewer.app", "Applications", "README - First Launch on macOS.txt"):
            if required not in root_ls:
                raise RuntimeError(f"Missing {required!r} in DMG root:\n{root_ls}")
        print("  [OK] DMG root contains MulimgViewer.app, Applications symlink, and README", flush=True)

        macos_ls = subprocess.check_output(
            [str(hfsplus), str(extracted_hfs), "ls", "/MulimgViewer.app/Contents/MacOS"], text=True
        )
        if "100755" not in macos_ls or "MulimgViewer" not in macos_ls or "MulimgViewer-bin" not in macos_ls:
            raise RuntimeError(f"Unexpected Contents/MacOS listing:\n{macos_ls}")
        print("  [OK] Contents/MacOS/MulimgViewer (0755) and MulimgViewer-bin symlink verified", flush=True)

        # Extract key files and inspect them
        checks = [
            ("/MulimgViewer.app/Contents/Info.plist", "Info.plist", False),
            ("/MulimgViewer.app/Contents/Resources/MulimgViewer.icns", "MulimgViewer.icns", False),
            ("/MulimgViewer.app/Contents/MacOS/MulimgViewer", "MulimgViewer", False),
            ("/MulimgViewer.app/Contents/Resources/viewer/src/mulimgviewer/src/macos_theme.py", "macos_theme.py", False),
            ("/MulimgViewer.app/Contents/Resources/runtime/bin/python3.11", "python3.11", True),
            ("/MulimgViewer.app/Contents/Resources/runtime/bin/ffmpeg", "ffmpeg", True),
            ("/MulimgViewer.app/Contents/Resources/runtime/bin/ffprobe", "ffprobe", True),
            ("/MulimgViewer.app/Contents/Resources/runtime/lib/libpython3.11.dylib", "libpython3.11.dylib", True),
            ("/MulimgViewer.app/Contents/Resources/runtime/lib/libwx_osx_cocoau_core-3.3.4.0.0.dylib", "libwx_core.dylib", True),
            ("/MulimgViewer.app/Contents/Resources/runtime/lib/python3.11/site-packages/wx/_core.cpython-311-darwin.so", "wx_core.so", True),
            ("/MulimgViewer.app/Contents/Resources/runtime/lib/python3.11/site-packages/av/_core.cpython-311-darwin.so", "av_core.so", True),
            ("/MulimgViewer.app/Contents/Resources/runtime/lib/python3.11/site-packages/PIL/_imaging.cpython-311-darwin.so", "pil_imaging.so", True),
        ]
        for hfs_path, local_name, check_sig in checks:
            out_file = Path(tmp) / local_name
            subprocess.run([str(hfsplus), str(extracted_hfs), "extract", hfs_path, str(out_file)], check=True)
            if out_file.stat().st_size == 0:
                raise RuntimeError(f"Extracted file is empty: {hfs_path}")
            if local_name == "Info.plist":
                with out_file.open("rb") as pf:
                    plist = plistlib.load(pf)
                assert plist["CFBundleExecutable"] == "MulimgViewer"
                assert plist["LSArchitecturePriority"] == ["arm64"]
            elif local_name == "MulimgViewer.icns":
                assert out_file.read_bytes()[:4] == b"icns"
            elif check_sig:
                if old_prefix and old_prefix.encode("utf-8") in out_file.read_bytes():
                    raise RuntimeError(f"Stale staging prefix found in {hfs_path}")
                sig_out = subprocess.check_output(
                    [str(rcodesign), "print-signature-info", str(out_file)], text=True
                )
                if "CodeDirectory" not in sig_out or "sha256:" not in sig_out:
                    raise RuntimeError(f"Missing CodeDirectory SHA-256 signature on {hfs_path}:\n{sig_out}")
        print(f"  [OK] Extracted & verified {len(checks)} critical app files and Apple Silicon Mach-O signatures", flush=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--runtime-prefix",
        type=Path,
        required=True,
        help="Path to the osx-arm64 Conda-Forge runtime environment.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=ROOT / "dist/desktop/MulimgViewer-macOS-arm64.dmg",
        help="Output .dmg file path.",
    )
    parser.add_argument(
        "--tools-dir",
        type=Path,
        default=None,
        help="Directory containing rcodesign, mkfs.hfsplus, hfs_populate, hfsplus, and dmg (Linux cross-build).",
    )
    parser.add_argument(
        "--work-dir",
        type=Path,
        default=None,
        help="Optional working directory for staging (defaults to a temporary directory).",
    )
    parser.add_argument(
        "--verify",
        action="store_true",
        help="Run round-trip DMG extraction and signature verification after building.",
    )
    args = parser.parse_args()

    runtime_prefix = args.runtime_prefix.resolve()
    if not (runtime_prefix / "bin/python3.11").is_file():
        raise SystemExit(f"Invalid osx-arm64 runtime prefix (missing bin/python3.11): {runtime_prefix}")

    output_dmg = args.output.resolve()
    tools_dir = args.tools_dir.resolve() if args.tools_dir else None
    rcodesign_bin = (tools_dir / "rcodesign") if tools_dir else None
    version = read_app_version()

    print(f"Building MulimgViewer {version} for macOS Apple Silicon (arm64)...", flush=True)
    tmp_ctx = tempfile.TemporaryDirectory(prefix="miv-macos-stage-") if args.work_dir is None else None
    try:
        work = Path(tmp_ctx.name) if tmp_ctx else args.work_dir.resolve()
        dmg_stage = work / "dmg_root"
        if dmg_stage.exists():
            shutil.rmtree(dmg_stage)
        app_bundle = dmg_stage / "MulimgViewer.app"
        contents = app_bundle / "Contents"
        macos_dir = contents / "MacOS"
        resources_dir = contents / "Resources"
        viewer_dir = resources_dir / "viewer"
        runtime_dir = resources_dir / "runtime"

        macos_dir.mkdir(parents=True, exist_ok=True)
        resources_dir.mkdir(parents=True, exist_ok=True)

        # 1. Info.plist, launcher, and macOS 27 squircle .icns
        write_info_plist(contents / "Info.plist", version)
        write_launcher_script(macos_dir / "MulimgViewer")
        os.symlink("../Resources/runtime/bin/python3.11", macos_dir / "MulimgViewer-bin")
        os.symlink("Resources/runtime/lib", contents / "lib")
        generate_icns(ROOT / "src/mulimgviewer/mulimgviewer.png", resources_dir / "MulimgViewer.icns")
        print("  [1/5] Generated Info.plist, launcher, and macOS 27 Retina .icns", flush=True)

        # 2. Stage viewer sources
        viewer_count = stage_viewer_sources(viewer_dir)
        print(f"  [2/5] Staged {viewer_count} viewer runtime files", flush=True)

        # 3. Copy & prune osx-arm64 runtime
        copy_and_prune_runtime(runtime_prefix, runtime_dir)
        print("  [3/5] Copied & pruned osx-arm64 runtime", flush=True)

        # 4. Relocate paths & ad-hoc sign all Mach-O binaries
        macho_files, _, _ = patch_macho_load_commands_and_prefix(
            runtime_dir,
            old_prefix=str(runtime_prefix),
            new_prefix=DEFAULT_TARGET_PREFIX,
        )
        # Double-check zero remaining staging prefix bytes in any Mach-O
        old_b = str(runtime_prefix).encode("utf-8")
        stale = [p for p in macho_files if old_b in p.read_bytes()]
        if stale:
            raise RuntimeError(f"Stale staging prefix remained in {len(stale)} Mach-O files: {stale[:5]}")
        sign_macho_binaries(macho_files, rcodesign_bin)
        print("  [4/5] Relocated and ad-hoc signed all arm64 Mach-O binaries", flush=True)

        # 5. Stage DMG root (/Applications symlink + README) and pack .dmg
        os.symlink("/Applications", dmg_stage / "Applications")
        write_dmg_readme(dmg_stage / "README - First Launch on macOS.txt", version)
        build_dmg_from_stage(dmg_stage, output_dmg, "MulimgViewer", tools_dir)
        print(f"  [5/5] Built {output_dmg} ({output_dmg.stat().st_size / (1024 * 1024):.2f} MiB)", flush=True)

        if args.verify:
            verify_dmg(output_dmg, tools_dir, old_prefix=str(runtime_prefix))
    finally:
        if tmp_ctx is not None:
            tmp_ctx.cleanup()


if __name__ == "__main__":
    main()
