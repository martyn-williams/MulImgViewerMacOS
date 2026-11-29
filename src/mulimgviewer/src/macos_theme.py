"""macOS 27 Liquid Glass visual theme, Retina vector icons, and native Cocoa vibrancy."""
from __future__ import annotations

import ctypes
import ctypes.util
import math
import sys
import wx

# Appearance modes: 'auto' | 'light' | 'dark'
# Glass opacity presets (inspired by macOS 27's Liquid Glass appearance slider):
# 'clear' | 'balanced' | 'tinted'
DEFAULT_APPEARANCE = "auto"
DEFAULT_GLASS_STYLE = "balanced"

_state = {
    "appearance": DEFAULT_APPEARANCE,
    "glass_style": DEFAULT_GLASS_STYLE,
}


def get_theme_state():
    return dict(_state)


def set_theme_state(appearance=None, glass_style=None):
    if appearance in ("auto", "light", "dark"):
        _state["appearance"] = appearance
    if glass_style in ("clear", "balanced", "tinted"):
        _state["glass_style"] = glass_style


def is_dark_mode():
    mode = _state["appearance"]
    if mode == "dark":
        return True
    if mode == "light":
        return False
    try:
        app_appearance = wx.SystemSettings.GetAppearance()
        if app_appearance is not None:
            return bool(app_appearance.IsDark())
    except Exception:
        pass
    bg = wx.SystemSettings.GetColour(wx.SYS_COLOUR_WINDOW)
    lum = 0.2126 * bg.Red() + 0.7152 * bg.Green() + 0.0722 * bg.Blue()
    return lum < 128


def blend_colour(c1, c2, ratio):
    r = max(0.0, min(1.0, float(ratio)))
    return wx.Colour(
        round(c1.Red() * (1.0 - r) + c2.Red() * r),
        round(c1.Green() * (1.0 - r) + c2.Green() * r),
        round(c1.Blue() * (1.0 - r) + c2.Blue() * r),
    )


def get_palette():
    """Return macOS 27 Liquid Glass semantic colors for the active appearance & glass preset."""
    dark = is_dark_mode()
    glass = _state["glass_style"]

    if dark:
        if glass == "clear":
            window_bg = wx.Colour(20, 22, 28)
            sidebar_bg = wx.Colour(24, 27, 34)
            canvas_bg = wx.Colour(15, 17, 22)
            toolbar_top = wx.Colour(40, 45, 56)
            toolbar_bot = wx.Colour(30, 34, 43)
            card_bg = wx.Colour(32, 36, 46)
            card_header = wx.Colour(40, 46, 58)
            card_header_hover = wx.Colour(50, 58, 74)
            card_border = wx.Colour(58, 66, 82)
            specular = wx.Colour(84, 95, 118)
        elif glass == "tinted":
            window_bg = wx.Colour(24, 26, 32)
            sidebar_bg = wx.Colour(28, 31, 38)
            canvas_bg = wx.Colour(18, 20, 25)
            toolbar_top = wx.Colour(46, 51, 62)
            toolbar_bot = wx.Colour(36, 40, 50)
            card_bg = wx.Colour(38, 42, 52)
            card_header = wx.Colour(48, 54, 66)
            card_header_hover = wx.Colour(60, 67, 82)
            card_border = wx.Colour(74, 83, 102)
            specular = wx.Colour(98, 110, 134)
        else:  # balanced
            window_bg = wx.Colour(22, 24, 30)
            sidebar_bg = wx.Colour(26, 29, 36)
            canvas_bg = wx.Colour(17, 19, 24)
            toolbar_top = wx.Colour(43, 48, 59)
            toolbar_bot = wx.Colour(33, 37, 46)
            card_bg = wx.Colour(35, 39, 49)
            card_header = wx.Colour(44, 50, 62)
            card_header_hover = wx.Colour(55, 62, 78)
            card_border = wx.Colour(64, 73, 90)
            specular = wx.Colour(90, 102, 126)

        return {
            "dark": True,
            "glass": glass,
            "window_bg": window_bg,
            "sidebar_bg": sidebar_bg,
            "canvas_bg": canvas_bg,
            "toolbar_top": toolbar_top,
            "toolbar_bot": toolbar_bot,
            "toolbar_border": card_border,
            "toolbar_specular": specular,
            "toolbar_shadow": wx.Colour(10, 12, 16),
            "card_bg": card_bg,
            "card_header": card_header,
            "card_header_hover": card_header_hover,
            "card_header_focus": wx.Colour(36, 58, 86),
            "card_border": card_border,
            "card_specular": specular,
            "input_bg": wx.Colour(26, 29, 37),
            "input_fg": wx.Colour(242, 244, 248),
            "text_primary": wx.Colour(242, 244, 248),
            "text_secondary": wx.Colour(164, 173, 190),
            "text_muted": wx.Colour(122, 132, 150),
            "accent": wx.Colour(10, 132, 255),
            "accent_soft": wx.Colour(28, 56, 92),
            "btn_bg": wx.Colour(48, 53, 66),
            "btn_hover": wx.Colour(60, 67, 82),
            "icon_fg": wx.Colour(242, 244, 248),
            "icon_active": wx.Colour(74, 163, 255),
            "separator": wx.Colour(66, 74, 90),
            "status_bg": wx.Colour(25, 28, 35),
        }

    # Light Mode — macOS 27 Liquid Glass
    if glass == "clear":
        window_bg = wx.Colour(241, 244, 249)
        sidebar_bg = wx.Colour(236, 240, 247)
        canvas_bg = wx.Colour(233, 237, 243)
        toolbar_top = wx.Colour(255, 255, 255)
        toolbar_bot = wx.Colour(244, 247, 252)
        card_bg = wx.Colour(251, 253, 255)
        card_header = wx.Colour(242, 246, 252)
        card_header_hover = wx.Colour(231, 238, 249)
        card_border = wx.Colour(210, 218, 231)
        specular = wx.Colour(255, 255, 255)
    elif glass == "tinted":
        window_bg = wx.Colour(231, 236, 244)
        sidebar_bg = wx.Colour(225, 231, 241)
        canvas_bg = wx.Colour(226, 231, 239)
        toolbar_top = wx.Colour(248, 250, 254)
        toolbar_bot = wx.Colour(235, 240, 248)
        card_bg = wx.Colour(255, 255, 255)
        card_header = wx.Colour(236, 241, 249)
        card_header_hover = wx.Colour(223, 232, 246)
        card_border = wx.Colour(184, 196, 216)
        specular = wx.Colour(255, 255, 255)
    else:  # balanced
        window_bg = wx.Colour(236, 240, 246)
        sidebar_bg = wx.Colour(231, 236, 244)
        canvas_bg = wx.Colour(229, 234, 241)
        toolbar_top = wx.Colour(253, 254, 255)
        toolbar_bot = wx.Colour(241, 245, 251)
        card_bg = wx.Colour(254, 255, 255)
        card_header = wx.Colour(240, 244, 250)
        card_header_hover = wx.Colour(228, 236, 248)
        card_border = wx.Colour(198, 208, 224)
        specular = wx.Colour(255, 255, 255)

    return {
        "dark": False,
        "glass": glass,
        "window_bg": window_bg,
        "sidebar_bg": sidebar_bg,
        "canvas_bg": canvas_bg,
        "toolbar_top": toolbar_top,
        "toolbar_bot": toolbar_bot,
        "toolbar_border": card_border,
        "toolbar_specular": specular,
        "toolbar_shadow": wx.Colour(206, 214, 228),
        "card_bg": card_bg,
        "card_header": card_header,
        "card_header_hover": card_header_hover,
        "card_header_focus": wx.Colour(216, 232, 252),
        "card_border": card_border,
        "card_specular": specular,
        "input_bg": wx.Colour(255, 255, 255),
        "input_fg": wx.Colour(28, 30, 36),
        "text_primary": wx.Colour(28, 30, 36),
        "text_secondary": wx.Colour(90, 98, 114),
        "text_muted": wx.Colour(118, 127, 144),
        "accent": wx.Colour(0, 122, 255),
        "accent_soft": wx.Colour(222, 237, 255),
        "btn_bg": wx.Colour(245, 248, 253),
        "btn_hover": wx.Colour(232, 239, 250),
        "icon_fg": wx.Colour(29, 31, 37),
        "icon_active": wx.Colour(0, 122, 255),
        "separator": wx.Colour(204, 212, 226),
        "status_bg": wx.Colour(238, 242, 248),
    }


def make_ui_font(delta=0, bold=False, base_window=None):
    """Return crisp system UI font (SF Pro on macOS, system sans elsewhere)."""
    base = base_window.GetFont() if base_window is not None else wx.SystemSettings.GetFont(wx.SYS_DEFAULT_GUI_FONT)
    font = wx.Font(base)
    size = max(8, font.GetPointSize() + delta)
    font.SetPointSize(size)
    if bold:
        font.MakeBold()
    return font


# ---------------------------------------------------------------------------
# Crisp Retina 2x SF-Symbol-Inspired Vector Icons (4x supersampled Pillow RGBA)
# ---------------------------------------------------------------------------
def _render_vector_icon(kind, colour, size=18, scale=1.0):
    """Render razor-sharp anti-aliased RGBA icons via 4x supersampling (reliable across macOS/GTK/Win)."""
    from PIL import Image, ImageDraw

    px = max(14, int(round(size * scale)))
    ss = 4
    w = px * ss
    img = Image.new("RGBA", (w, w), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    rgba = (colour.Red(), colour.Green(), colour.Blue(), 255)
    sw = max(2, int(round(1.65 * scale * ss)))
    sw_thin = max(2, int(round(1.35 * scale * ss)))

    def pt(x, y):
        return (x / 18.0 * w, y / 18.0 * w)

    def line(points, width=sw):
        pts = [pt(x, y) for x, y in points]
        draw.line(pts, fill=rgba, width=width, joint="curve")
        r = width / 2.0
        for cx, cy in pts:
            draw.ellipse((cx - r, cy - r, cx + r, cy + r), fill=rgba)

    if kind == "open":
        # macOS SF-style folder outline
        draw.rounded_rectangle(
            (*pt(2.0, 6.2), *pt(16.0, 14.8)),
            radius=int(round(1.8 / 18.0 * w)),
            outline=rgba,
            width=sw,
        )
        line([(2.4, 6.4), (2.4, 4.8), (7.0, 4.8), (8.6, 6.4)], width=sw)

    elif kind == "save":
        # macOS SF-style tray with downward save/export arrow
        line([(9.0, 2.4), (9.0, 10.8)], width=sw)
        line([(5.6, 7.6), (9.0, 11.0), (12.4, 7.6)], width=sw)
        line([(2.8, 11.2), (2.8, 14.6), (15.2, 14.6), (15.2, 11.2)], width=sw)

    elif kind == "prev":
        line([(11.6, 3.6), (6.2, 9.0), (11.6, 14.4)], width=sw)

    elif kind == "next":
        line([(6.4, 3.6), (11.8, 9.0), (6.4, 14.4)], width=sw)

    elif kind == "play":
        draw.polygon([pt(5.2, 3.4), pt(14.6, 9.0), pt(5.2, 14.6)], fill=rgba)

    elif kind == "pause":
        r = int(round(1.2 / 18.0 * w))
        draw.rounded_rectangle((*pt(4.6, 3.4), *pt(7.8, 14.6)), radius=r, fill=rgba)
        draw.rounded_rectangle((*pt(10.2, 3.4), *pt(13.4, 14.6)), radius=r, fill=rgba)

    elif kind == "refresh":
        # Circular arrow clockwise
        bbox = (*pt(3.4, 3.4), *pt(14.6, 14.6))
        draw.arc(bbox, start=35, end=325, fill=rgba, width=sw)
        line([(11.6, 2.8), (14.6, 5.8), (10.6, 6.4)], width=sw_thin)

    elif kind == "magnifier":
        draw.ellipse((*pt(2.6, 2.6), *pt(12.2, 12.2)), outline=rgba, width=sw)
        line([(11.0, 11.0), (15.4, 15.4)], width=sw)
        line([(7.4, 5.2), (7.4, 9.6)], width=sw_thin)
        line([(5.2, 7.4), (9.6, 7.4)], width=sw_thin)

    elif kind == "rotate":
        bbox = (*pt(3.4, 4.0), *pt(14.6, 15.2))
        draw.arc(bbox, start=-45, end=225, fill=rgba, width=sw)
        line([(11.4, 2.6), (14.4, 5.4), (10.6, 6.2)], width=sw_thin)

    elif kind == "flip":
        # Vertical mirror axis + left filled triangle + right outlined triangle
        line([(9.0, 2.4), (9.0, 15.6)], width=sw_thin)
        draw.polygon([pt(7.0, 4.4), pt(2.4, 13.6), pt(7.0, 13.6)], fill=rgba)
        line([(11.0, 4.4), (15.6, 13.6), (11.0, 13.6), (11.0, 4.4)], width=sw_thin)

    final = img.resize((px, px), Image.LANCZOS)
    return wx.Bitmap.FromBufferRGBA(px, px, final.tobytes())


def make_icon_bundle(kind, colour, size=18):
    """Build a HiDPI/Retina BitmapBundle (1x + 2x) for crisp macOS & Linux rendering."""
    bmp1 = _render_vector_icon(kind, colour, size=size, scale=1.0)
    bmp2 = _render_vector_icon(kind, colour, size=size, scale=2.0)
    if hasattr(wx, "BitmapBundle") and hasattr(wx.BitmapBundle, "FromBitmaps"):
        try:
            return wx.BitmapBundle.FromBitmaps([bmp1, bmp2])
        except Exception:
            pass
    return bmp1


# ---------------------------------------------------------------------------
# Native macOS 27 Cocoa Window Integration (safe no-op on non-Darwin)
# ---------------------------------------------------------------------------
def _apply_native_macos_chrome(frame):
    """Enable native translucent titlebar & Liquid Glass appearance on macOS (wxOSX)."""
    if sys.platform != "darwin":
        return
    try:
        objc_path = ctypes.util.find_library("objc")
        if not objc_path:
            return
        objc = ctypes.cdll.LoadLibrary(objc_path)
        objc.objc_getClass.restype = ctypes.c_void_p
        objc.objc_getClass.argtypes = [ctypes.c_char_p]
        objc.sel_registerName.restype = ctypes.c_void_p
        objc.sel_registerName.argtypes = [ctypes.c_char_p]

        # Resolve NSWindow from wx.Frame handle (NSView*)
        ns_view = frame.GetHandle()
        if not ns_view:
            return

        msg_ptr = ctypes.CFUNCTYPE(ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p)(("objc_msgSend", objc))
        msg_bool = ctypes.CFUNCTYPE(None, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_bool)(("objc_msgSend", objc))
        msg_void_ptr = ctypes.CFUNCTYPE(None, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p)(("objc_msgSend", objc))
        msg_str = ctypes.CFUNCTYPE(ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_char_p)(("objc_msgSend", objc))

        ns_window = msg_ptr(ns_view, objc.sel_registerName(b"window"))
        if not ns_window:
            return

        # Transparent unified titlebar so Liquid Glass window backdrop flows seamlessly
        msg_bool(ns_window, objc.sel_registerName(b"setTitlebarAppearsTransparent:"), True)

        # Match explicit user Light/Dark override with native NSAppearance (or nil for System Auto)
        mode = _state["appearance"]
        if mode in ("light", "dark"):
            ns_string_cls = objc.objc_getClass(b"NSString")
            ns_appearance_cls = objc.objc_getClass(b"NSAppearance")
            app_name = b"NSAppearanceNameDarkAqua" if mode == "dark" else b"NSAppearanceNameAqua"
            name_str = msg_str(ns_string_cls, objc.sel_registerName(b"stringWithUTF8String:"), app_name)
            sel_named = objc.sel_registerName(b"appearanceNamed:")
            msg_ptr_arg = ctypes.CFUNCTYPE(ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p)(("objc_msgSend", objc))
            appearance_obj = msg_ptr_arg(ns_appearance_cls, sel_named, name_str)
            msg_void_ptr(ns_window, objc.sel_registerName(b"setAppearance:"), appearance_obj)
        else:
            msg_void_ptr(ns_window, objc.sel_registerName(b"setAppearance:"), None)

        # Match NSWindow background color to our Liquid Glass palette
        pal = get_palette()
        bg = pal["window_bg"]
        ns_color_cls = objc.objc_getClass(b"NSColor")
        msg_rgba = ctypes.CFUNCTYPE(
            ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p,
            ctypes.c_double, ctypes.c_double, ctypes.c_double, ctypes.c_double,
        )(("objc_msgSend", objc))
        ns_color = msg_rgba(
            ns_color_cls,
            objc.sel_registerName(b"colorWithSRGBRed:green:blue:alpha:"),
            bg.Red() / 255.0, bg.Green() / 255.0, bg.Blue() / 255.0, 1.0,
        )
        msg_void_ptr(ns_window, objc.sel_registerName(b"setBackgroundColor:"), ns_color)
    except Exception:
        pass


# ---------------------------------------------------------------------------
# Liquid Glass Toolbar Surface Painter
# ---------------------------------------------------------------------------
def _paint_glass_toolbar(panel):
    """Paint a concentric macOS 27 Liquid Glass floating capsule bar."""
    def on_paint(event):
        pal = get_palette()
        dc = wx.AutoBufferedPaintDC(panel)
        w, h = panel.GetClientSize()
        dc.SetBackground(wx.Brush(pal["window_bg"]))
        dc.Clear()
        if w <= 8 or h <= 8:
            return
        gc = wx.GraphicsContext.Create(dc)
        if gc is None:
            return

        # Floating capsule inset
        pad_x, pad_y = 2.0, 1.0
        cw = max(1.0, w - pad_x * 2)
        ch = max(1.0, h - pad_y * 2 - 1.0)
        radius = min(13.0, ch / 2.0)

        # Subtle bottom depth shadow
        shadow_pen = gc.CreatePen(wx.GraphicsPenInfo(pal["toolbar_shadow"]).Width(1.0))
        gc.SetPen(shadow_pen)
        gc.SetBrush(wx.NullGraphicsBrush)
        gc.DrawRoundedRectangle(pad_x, pad_y + 1.0, cw, ch, radius)

        # Vertical frosted glass gradient fill
        grad = gc.CreateLinearGradientBrush(
            0.0, pad_y, 0.0, pad_y + ch,
            pal["toolbar_top"], pal["toolbar_bot"],
        )
        gc.SetBrush(grad)
        gc.SetPen(gc.CreatePen(wx.GraphicsPenInfo(pal["toolbar_border"]).Width(1.0)))
        gc.DrawRoundedRectangle(pad_x, pad_y, cw, ch, radius)

        # macOS 27 signature specular top highlight rim
        spec_pen = gc.CreatePen(wx.GraphicsPenInfo(pal["toolbar_specular"]).Width(1.0))
        gc.SetPen(spec_pen)
        gc.StrokeLine(pad_x + radius, pad_y + 1.0, pad_x + cw - radius, pad_y + 1.0)
        del gc

    if not getattr(panel, "_macos27_glass_bound", False):
        panel.SetBackgroundStyle(wx.BG_STYLE_PAINT)
        panel.Bind(wx.EVT_PAINT, on_paint)
        panel.Bind(wx.EVT_SIZE, lambda e: (panel.Refresh(False), e.Skip()))
        panel._macos27_glass_bound = True


def _apply_toolbar_button_style(btn, icon_kind, pal, is_toggle=False, active=False):
    """Apply crisp Retina SF-style vector icon and compact pill geometry."""
    colour = pal["icon_active"] if active else pal["icon_fg"]
    bundle = make_icon_bundle(icon_kind, colour, size=18)
    # Only reset label/font once or when non-empty; repeated SetLabel("") on realized wxGTK3 buttons clears GtkImage
    if not getattr(btn, "_macos27_icon_init", False):
        small_font = make_ui_font(delta=-1, base_window=btn)
        btn.SetFont(small_font)
        btn._macos27_icon_init = True
    if btn.GetLabel():
        btn.SetLabel("")
    if hasattr(btn, "SetBitmap"):
        btn.SetBitmap(bundle)
    # On macOS Cocoa, NSButton fits 18px icons cleanly inside 36x28; GTK3 themes need 32px height
    target = btn.FromDIP(wx.Size(36, 28) if wx.Platform == "__WXMAC__" else wx.Size(48, 32))
    btn.SetMinSize(target)
    btn.SetMaxSize(target)
    btn.SetInitialSize(target)
    if wx.Platform != "__WXMAC__":
        bg = pal["accent_soft"] if active else pal["toolbar_top"]
        btn.SetBackgroundColour(bg)
        btn.SetForegroundColour(colour)
    btn.Refresh(False)


def sync_play_button_icon(frame):
    """Keep the Play/Pause toolbar button icon synced with playback state."""
    btn = getattr(frame, "play", None)
    if btn is None:
        return
    pal = get_palette()
    playing = bool(getattr(getattr(frame, "shared_config", None), "is_playing", False))
    _apply_toolbar_button_style(btn, "pause" if playing else "play", pal, active=playing)


def sync_tool_toggle_icons(frame):
    """Update active accent tint on Magnifier / Rotate / Flip toggle buttons."""
    pal = get_palette()
    for attr, kind in (("magnifier", "magnifier"), ("rotation", "rotate"), ("flip", "flip")):
        btn = getattr(frame, attr, None)
        if btn is not None:
            _apply_toolbar_button_style(btn, kind, pal, is_toggle=True, active=bool(btn.GetValue()))


# ---------------------------------------------------------------------------
# Main Viewer & Auxiliary Windows Theming
# ---------------------------------------------------------------------------
def apply_main_theme(frame):
    """Apply macOS 27 Liquid Glass styling to the main MulimgViewer frame."""
    if getattr(frame, "_is_closing", False) or frame.IsBeingDeleted():
        return
    pal = get_palette()

    frame.SetBackgroundColour(pal["window_bg"])
    if hasattr(frame, "viewer_container_panel"):
        frame.viewer_container_panel.SetBackgroundColour(pal["window_bg"])
    if hasattr(frame, "viewer_settings_splitter"):
        frame.viewer_settings_splitter.SetBackgroundColour(pal["window_bg"])

    # Floating Liquid Glass toolbar
    toolbar = getattr(frame, "playback_toolbar_panel", None)
    if toolbar is not None:
        toolbar.SetBackgroundColour(pal["window_bg"])
        _paint_glass_toolbar(toolbar)

        ui_font = make_ui_font(delta=0, base_window=frame)
        for attr, kind in (
            ("button_open_all", "open"),
            ("save_butoon", "save"),
            ("left_arrow_button", "prev"),
            ("right_arrow_button", "next"),
            ("refresh_button", "refresh"),
        ):
            btn = getattr(frame, attr, None)
            if btn is not None:
                _apply_toolbar_button_style(btn, kind, pal)
        sync_play_button_icon(frame)
        sync_tool_toggle_icons(frame)

        # Replace WrapSizer's EXTEND_LAST_ON_EACH_LINE flag so the final button (flip) stays pill-sized
        # and ensure uniform vertical centering across all toolbar controls.
        tb_sizer = toolbar.GetSizer()
        if tb_sizer is not None and not getattr(toolbar, "_macos27_sizer_rebuilt", False):
            new_sizer = wx.WrapSizer(wx.HORIZONTAL, 0)
            items = list(tb_sizer.GetChildren())
            saved = []
            for item in items:
                win = item.GetWindow()
                if win is not None:
                    flag = item.GetFlag()
                    if win in (getattr(frame, "play", None), getattr(frame, "flip", None)):
                        flag |= wx.ALIGN_CENTER_VERTICAL
                    saved.append((win, 0, flag, item.GetBorder()))
            for win, _, _, _ in saved:
                tb_sizer.Detach(win)
            for win, prop, flag, border in saved:
                new_sizer.Add(win, prop, flag, border)
            toolbar.SetSizer(new_sizer, deleteOld=True)
            toolbar._macos27_sizer_rebuilt = True

        # Clean pill input/slider controls in toolbar
        if hasattr(frame, "slider_value"):
            frame.slider_value.SetFont(ui_font)
            if wx.Platform != "__WXMAC__":
                frame.slider_value.SetBackgroundColour(pal["input_bg"])
                frame.slider_value.SetForegroundColour(pal["input_fg"])
        if hasattr(frame, "slider_value_max"):
            frame.slider_value_max.SetFont(ui_font)
            frame.slider_value_max.SetForegroundColour(pal["text_secondary"])
            if wx.Platform != "__WXMAC__":
                frame.slider_value_max.SetBackgroundColour(pal["toolbar_bot"])
        if hasattr(frame, "choice_input_mode"):
            frame.choice_input_mode.SetFont(ui_font)
            if wx.Platform != "__WXMAC__":
                frame.choice_input_mode.SetBackgroundColour(pal["input_bg"])
                frame.choice_input_mode.SetForegroundColour(pal["input_fg"])
        if hasattr(frame, "slider_img") and wx.Platform != "__WXMAC__":
            frame.slider_img.SetBackgroundColour(pal["toolbar_bot"])

        toolbar.Layout()
        toolbar.Refresh(False)

    # Image viewport stage
    if hasattr(frame, "scrolledWindow_img"):
        frame.scrolledWindow_img.SetBackgroundColour(pal["canvas_bg"])
    if hasattr(frame, "img_panel"):
        frame.img_panel.SetBackgroundColour(pal["canvas_bg"])
    if hasattr(frame, "empty_view_hint"):
        hint_font = make_ui_font(delta=2, bold=False, base_window=frame)
        frame.empty_view_hint.SetFont(hint_font)
        frame.empty_view_hint.SetForegroundColour(pal["text_muted"])
        if wx.Platform != "__WXMAC__":
            frame.empty_view_hint.SetBackgroundColour(pal["canvas_bg"])

    # Liquid Glass inspector sidebar
    sidebar = getattr(frame, "scrolledWindow_set", None)
    if sidebar is not None:
        sidebar.SetBackgroundColour(pal["sidebar_bg"])
        compact_font = make_ui_font(delta=-1 if wx.Platform != "__WXMAC__" else 0, base_window=frame)
        for btn_name in ("settings_expand_button", "settings_collapse_button"):
            btn = getattr(frame, btn_name, None)
            if btn is not None:
                btn.SetFont(compact_font)
                if wx.Platform != "__WXMAC__":
                    btn.SetBackgroundColour(pal["btn_bg"])
                    btn.SetForegroundColour(pal["text_primary"])
        if hasattr(frame, "settings_apply_hint"):
            frame.settings_apply_hint.SetFont(compact_font)
            frame.settings_apply_hint.SetForegroundColour(pal["text_muted"])
            if wx.Platform != "__WXMAC__":
                frame.settings_apply_hint.SetBackgroundColour(pal["sidebar_bg"])

        # Style all SettingsSection cards & nested controls
        if hasattr(frame, "_settings_sections"):
            for section in frame._settings_sections().values():
                if hasattr(section, "_style"):
                    section._style()

    # Status bar tint
    bar = getattr(frame, "main_status_bar", None)
    if bar is not None:
        bar.SetFont(make_ui_font(delta=-1 if wx.Platform != "__WXMAC__" else 0, base_window=frame))
        if wx.Platform != "__WXMAC__":
            bar.SetBackgroundColour(pal["status_bg"])
            bar.SetForegroundColour(pal["text_secondary"])

    # Native macOS 27 Cocoa titlebar/vibrancy
    wx.CallAfter(_apply_native_macos_chrome, frame)
    frame.Layout()
    frame.Refresh(False)


def apply_auxiliary_theme(frame):
    """Apply macOS 27 Liquid Glass styling to About, PathSelectFrame, and IndexTable."""
    if frame is None or frame.IsBeingDeleted():
        return
    pal = get_palette()
    frame.SetBackgroundColour(pal["window_bg"])
    ui_font = make_ui_font(delta=0, base_window=frame)

    def _style_tree(win):
        for child in win.GetChildren():
            if isinstance(child, wx.Panel):
                child.SetBackgroundColour(pal["window_bg"])
            elif isinstance(child, wx.StaticText):
                child.SetForegroundColour(pal["text_primary"])
                if wx.Platform != "__WXMAC__":
                    child.SetBackgroundColour(pal["window_bg"])
            elif isinstance(child, (wx.TextCtrl, wx.SearchCtrl)):
                child.SetFont(ui_font)
                if wx.Platform != "__WXMAC__":
                    child.SetBackgroundColour(pal["input_bg"])
                    child.SetForegroundColour(pal["input_fg"])
            elif isinstance(child, wx.Button):
                child.SetFont(ui_font)
                if wx.Platform != "__WXMAC__":
                    child.SetBackgroundColour(pal["btn_bg"])
                    child.SetForegroundColour(pal["text_primary"])
            elif isinstance(child, wx.Choice):
                child.SetFont(ui_font)
                if wx.Platform != "__WXMAC__":
                    child.SetBackgroundColour(pal["input_bg"])
                    child.SetForegroundColour(pal["input_fg"])
            elif isinstance(child, wx.ListCtrl):
                child.SetFont(ui_font)
                if wx.Platform != "__WXMAC__":
                    child.SetBackgroundColour(pal["card_bg"])
                    child.SetForegroundColour(pal["text_primary"])
            if child.GetChildren():
                _style_tree(child)

    _style_tree(frame)

    # Special polish for About product title (native system display font at 14pt bold, never hardcoded Arial)
    if hasattr(frame, "product_title"):
        title_font = make_ui_font(delta=0, bold=True, base_window=frame)
        title_font.SetPointSize(14)
        frame.product_title.SetFont(title_font)
        frame.product_title.SetForegroundColour(pal["text_primary"])
    if hasattr(frame, "about_txt"):
        frame.about_txt.SetBackgroundColour(pal["card_bg"])
        frame.about_txt.SetForegroundColour(pal["text_primary"])
    if hasattr(frame, "paths_text"):
        frame.paths_text.SetBackgroundColour(pal["card_bg"])
        frame.paths_text.SetForegroundColour(pal["text_primary"])

    wx.CallAfter(_apply_native_macos_chrome, frame)
    frame.Layout()
    frame.Refresh(False)


def refresh_all_windows():
    """Re-apply macOS 27 Liquid Glass theme across every open window."""
    for win in wx.GetTopLevelWindows():
        if win is None or win.IsBeingDeleted():
            continue
        if hasattr(win, "_settings_sections"):
            apply_main_theme(win)
            if hasattr(win, "_layout_settings_sections"):
                win._layout_settings_sections()
            if hasattr(win, "_appearance_menu_sync"):
                win._appearance_menu_sync()
        else:
            apply_auxiliary_theme(win)


def install_appearance_menu(frame):
    """Add macOS 27 Appearance & Liquid Glass Opacity menu to the main frame."""
    bar = getattr(frame, "main_menu_bar", None)
    if bar is None:
        return
    menu = wx.Menu()
    mode_items = {}
    for key, label in (
        ("auto", "System (Auto)"),
        ("light", "Light — Liquid Glass"),
        ("dark", "Dark — Liquid Glass"),
    ):
        item = menu.AppendRadioItem(wx.ID_ANY, label)
        mode_items[key] = item
        frame.Bind(wx.EVT_MENU, lambda e, k=key: (set_theme_state(appearance=k), refresh_all_windows()), item)

    menu.AppendSeparator()
    glass_items = {}
    for key, label in (
        ("clear", "Glass Opacity: Clear"),
        ("balanced", "Glass Opacity: Balanced"),
        ("tinted", "Glass Opacity: Tinted"),
    ):
        item = menu.AppendRadioItem(wx.ID_ANY, label)
        glass_items[key] = item
        frame.Bind(wx.EVT_MENU, lambda e, k=key: (set_theme_state(glass_style=k), refresh_all_windows()), item)

    def sync():
        mode_items.get(_state["appearance"], mode_items["auto"]).Check(True)
        glass_items.get(_state["glass_style"], glass_items["balanced"]).Check(True)

    frame._appearance_menu_items = mode_items
    frame._glass_menu_items = glass_items
    frame._appearance_menu_sync = sync
    bar.Append(menu, "Appearance")
    sync()
