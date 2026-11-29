import copy
import os
import sys
from pathlib import Path

import numpy as np
import wx

ROOT = os.path.dirname(os.path.dirname(__file__))


class MyTestEvent(wx.PyCommandEvent):

    def __init__(self, evtType, id=0):
        wx.PyCommandEvent.__init__(self, evtType, id)
        self.eventArgs = ""

    def GetEventArgs(self):
        return self.eventArgs

    def SetEventArgs(self, args):
        self.eventArgs = args


def get_resource_path(relative_path):
    if hasattr(sys, '_MEIPASS'):
        base = Path(sys._MEIPASS)
        for candidate in (base / 'src' / 'mulimgviewer' / relative_path,
                          base / 'mulimgviewer' / relative_path,
                          base / relative_path):
            if candidate.exists():
                return str(candidate)
        return str(base / 'src' / 'mulimgviewer' / relative_path)
    return str(Path(os.path.join(ROOT, relative_path)).absolute())


def _is_dir_writable(path):
    path = Path(path)
    try:
        if path.exists():
            return os.access(str(path), os.W_OK | os.X_OK)
        parent = path.parent
        while parent != parent.parent and not parent.exists():
            parent = parent.parent
        return os.access(str(parent), os.W_OK | os.X_OK)
    except OSError:
        return False


def get_user_config_dir(default_dir=None):
    """Return writable config directory, falling back to user app data on read-only bundles."""
    bundled = Path(default_dir) if default_dir is not None else Path(get_resource_path(str(Path("configs"))))
    override = os.environ.get("MULIMGVIEWER_CONFIG_DIR", "").strip()
    if override:
        target = Path(override).expanduser()
    elif _is_dir_writable(bundled):
        return bundled
    elif sys.platform == "darwin":
        target = Path.home() / "Library" / "Application Support" / "MulimgViewer" / "configs"
    elif os.name == "nt":
        target = Path(os.environ.get("APPDATA", str(Path.home()))) / "MulimgViewer" / "configs"
    else:
        target = Path(os.environ.get("XDG_CONFIG_HOME", str(Path.home() / ".config"))) / "MulimgViewer" / "configs"

    target.mkdir(parents=True, exist_ok=True)
    if bundled.is_dir() and bundled.resolve() != target.resolve():
        import shutil
        for name in ("default_config.json", "config_schema.json", "userdef_config.json"):
            src = bundled / name
            dst = target / name
            if src.is_file() and not dst.exists():
                try:
                    shutil.copy2(src, dst)
                except OSError:
                    pass
    return target


def get_user_cache_dir():
    """Return a writable cache_frames directory (leaf name preserved for cache safety checks)."""
    override = os.environ.get("MULIMGVIEWER_CACHE_DIR", "").strip()
    if override:
        base = Path(override).expanduser()
        target = base if base.name == "cache_frames" else base / "cache_frames"
        target.mkdir(parents=True, exist_ok=True)
        return target
    cwd_cache = Path.cwd() / "cache_frames"
    if _is_dir_writable(Path.cwd()):
        return cwd_cache
    if sys.platform == "darwin":
        target = Path.home() / "Library" / "Caches" / "MulimgViewer" / "cache_frames"
    elif os.name == "nt":
        target = Path(os.environ.get("LOCALAPPDATA", str(Path.home()))) / "MulimgViewer" / "cache_frames"
    else:
        target = Path(os.environ.get("XDG_CACHE_HOME", str(Path.home() / ".cache"))) / "MulimgViewer" / "cache_frames"
    target.mkdir(parents=True, exist_ok=True)
    return target


def solve_factor(num):
    # solve factors for a number
    list_factor = []
    i = 1
    if num > 2:
        while i <= num:
            i += 1
            if num % i == 0:
                list_factor.append(i)
            else:
                pass
    else:
        pass

    list_factor = list(set(list_factor))
    list_factor = np.sort(list_factor)
    return list_factor


def change_order(list_):
    if isinstance(list_[1], list):
        temp = copy.deepcopy(list_[0])
    else:
        temp = list_[0]
    list_[0] = list_[1]
    list_[1] = temp
    return list_


def rgb2hex(rgbcolor):
    # https://blog.csdn.net/Forter_J/article/details/89145794
    rgb = rgbcolor.split(',')
    strs = '#'
    for i in rgb:
        num = int(i)
        strs += str(hex(num))[-2:].replace('x', '0').upper()
    return strs
