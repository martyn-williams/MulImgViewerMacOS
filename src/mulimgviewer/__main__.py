r"""This module can be called by
`python -m <https://docs.python.org/3/library/__main__.html>`_.
"""
import sys
from pathlib import Path

import wx
import wx.lib.inspection
from PIL import ImageFile, Image

from .src.main import MulimgViewer
from .src.path_select import PathSelectFrame

ImageFile.LOAD_TRUNCATED_IMAGES = True
Image.MAX_IMAGE_PIXELS = None


class GuiManager:
    def __init__(self, UpdateUI, get_type):
        self.UpdateUI = UpdateUI
        self.get_type = get_type
        self.frameDict = {}

    def GetFrame(self, type_):
        f = self.frameDict.get(type_)
        if f is None:
            f = self.CreateFrame(type_)
            self.frameDict[type_] = f
        return f

    def CreateFrame(self, type_):
        global file_name
        input_path = None
        if file_name:
            candidate = Path(file_name)
            input_path = candidate if candidate.is_dir() else candidate.parent
        if type_ == 0:
            return MulimgViewer(None, self.UpdateUI, self.get_type, default_path=input_path)
        elif type_ == 1:
            return PathSelectFrame(None, self.UpdateUI, self.get_type)
        else:
            raise ValueError(f"Unknown frame type: {type_}")


class MainAPP(wx.App):
    def OnInit(self):
        self.SetAppName("MulimgViewer")
        self.SetAppDisplayName("MulimgViewer")
        self.manager = GuiManager(self.UpdateUI, self.get_type)
        self._last_manual_paths = []
        self.frame = [None, None]
        self.frame[0] = self.manager.GetFrame(0)  # 主窗口
        self.frame[1] = self.manager.GetFrame(1)  # 选择窗口
        self.frame[0].Show()
        self.SetTopWindow(self.frame[0])
        self.type = 0  # init show MulimgViewer
        return True

    def MacOpenFiles(self, fileNames):
        """Handle macOS Finder / Dock file & folder open events."""
        if not fileNames or not self.frame or not self.frame[0]:
            return
        frame = self.frame[0]
        paths = [str(p) for p in fileNames if p]
        if not paths:
            return
        first = Path(paths[0])
        if first.is_dir():
            if len(paths) > 1 and all(Path(p).is_dir() for p in paths):
                frame._open_image_input(paths, 1)
            else:
                frame._open_image_input(str(first), 2)
        elif first.is_file():
            frame._open_image_input(str(first.parent), 2)
        frame.Raise()

    def MacOpenFile(self, fileName):
        self.MacOpenFiles([fileName])

    def MacReopenApp(self):
        if self.frame and self.frame[0]:
            self.frame[0].Show(True)
            self.frame[0].Raise()

    def _normalize_paths(self, paths):
        if paths is None:
            return []
        if isinstance(paths, str):
            return [paths] if paths else []
        try:
            iterable = list(paths)
        except TypeError:
            return []
        normalized = []
        for item in iterable:
            if isinstance(item, str):
                if item:
                    normalized.append(item)
            else:
                normalized.append(str(item))
        return normalized

    def UpdateUI(self, type, input_path=None, parallel_to_sequential=None, video_manager = None,shared_config=None):
        """
        type: 1=PathSelectFrame, 0=MulimgViewer, -1=全部关闭
        input_path: list[str] 或 None
        parallel_to_sequential: 保持原参数
        """
        if video_manager is not None:
            self.video_manager = video_manager
            self.shared_config = shared_config
            if self.frame[1]:
                self.frame[1].set_video_manager(self.video_manager, self.shared_config)
        self.type = type
        self.thread = 4

        normalized_input = self._normalize_paths(input_path)
        ptos_flag = parallel_to_sequential
        if ptos_flag is None:
            frame0 = self.frame[0] if self.frame and self.frame[0] else None
            if frame0 is not None:
                shared_cfg = getattr(frame0, "shared_config", None)
                if shared_cfg is not None and hasattr(shared_cfg, "parallel_to_sequential"):
                    ptos_flag = bool(getattr(shared_cfg, "parallel_to_sequential", False))
                elif hasattr(frame0, "parallel_to_sequential"):
                    try:
                        ptos_flag = bool(frame0.parallel_to_sequential.GetValue())
                    except Exception:
                        ptos_flag = False
        if ptos_flag is None:
            ptos_flag = False
        if normalized_input:
            self._last_manual_paths = normalized_input
            if not self.frame[0].shared_config.video_mode:
                self.frame[0]._open_image_input(normalized_input,1)

        if type == -1:
            try:
                self.frame[0].close(None)
            except Exception:
                pass
            try:
                self.frame[1].close(None)
            except Exception:
                pass
            return True

        if type == 0:
            if self.frame[1]:
                self.frame[1].Show(False)
            self.frame[0].Show(True)
            self.SetTopWindow(self.frame[0])
            return True

        if type == 1:
            try:
                if self.frame[1]:
                    self.frame[1].Destroy()
            except Exception:
                pass
            self.frame[1] = None

            self.frame[1] = self.manager.CreateFrame(1)
            self.manager.frameDict[1] = self.frame[1]

            paths_to_show = None
            if normalized_input:
                paths_to_show = normalized_input
                self._last_manual_paths = normalized_input
            else:
                img_mgr = getattr(self.frame[0], "ImgManager", None)
                if img_mgr and getattr(img_mgr, "input_path", None):
                    paths_to_show = self._normalize_paths(img_mgr.input_path)
                    self._last_manual_paths = paths_to_show
                elif self._last_manual_paths:
                    paths_to_show = self._normalize_paths(self._last_manual_paths)

            if paths_to_show:
                try:
                    self.frame[1].refresh_txt(paths_to_show)
                except AttributeError:
                    self.frame[1].paths_text.Value = "\n".join(paths_to_show) + "\n"
            # 关键：重建后立刻把 vm 注入新实例
            if getattr(self, "video_manager", None) is not None:
                self.frame[1].set_video_manager(self.video_manager,self.shared_config)

            self.frame[1].Show(True)
            self.frame[1].Raise()
            self.SetTopWindow(self.frame[1])
            return True

        return True

    def get_type(self):
        return self.type

def main():
    global file_name
    # Ignore macOS LaunchServices process serial number flags (-psn_0_...)
    cli_args = [arg for arg in sys.argv[1:] if not arg.startswith("-psn_")]
    file_name = cli_args[0] if cli_args else None
    app = MainAPP()
    # 调试可打开：
    # wx.lib.inspection.InspectionTool().Show()
    app.MainLoop()


if __name__ == '__main__':
    main()
