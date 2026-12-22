"""Transparent, click-through, never-focused window (Win32 layered window).

It uses the built-in STATIC window class, so no window procedure is needed.
"""
import ctypes
from ctypes import wintypes as W

user32 = ctypes.WinDLL("user32", use_last_error=True)
gdi32 = ctypes.WinDLL("gdi32", use_last_error=True)


class BITMAPINFOHEADER(ctypes.Structure):
    _fields_ = [("biSize", W.DWORD), ("biWidth", W.LONG), ("biHeight", W.LONG),
                ("biPlanes", W.WORD), ("biBitCount", W.WORD),
                ("biCompression", W.DWORD), ("biSizeImage", W.DWORD),
                ("biXPelsPerMeter", W.LONG), ("biYPelsPerMeter", W.LONG),
                ("biClrUsed", W.DWORD), ("biClrImportant", W.DWORD)]


class BLENDFUNCTION(ctypes.Structure):
    _fields_ = [("BlendOp", ctypes.c_ubyte), ("BlendFlags", ctypes.c_ubyte),
                ("SourceConstantAlpha", ctypes.c_ubyte),
                ("AlphaFormat", ctypes.c_ubyte)]


def _sig(func, restype, *argtypes):
    # Declared types stop 64-bit handles from being truncated.
    func.restype, func.argtypes = restype, argtypes


_sig(user32.CreateWindowExW, W.HWND, W.DWORD, W.LPCWSTR, W.LPCWSTR, W.DWORD,
     ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int,
     W.HWND, W.HMENU, W.HINSTANCE, W.LPVOID)
_sig(user32.ShowWindow, W.BOOL, W.HWND, ctypes.c_int)
_sig(user32.SetWindowPos, W.BOOL, W.HWND, W.HWND, ctypes.c_int, ctypes.c_int,
     ctypes.c_int, ctypes.c_int, W.UINT)
_sig(user32.GetDC, W.HDC, W.HWND)
_sig(user32.ReleaseDC, ctypes.c_int, W.HWND, W.HDC)
_sig(user32.UpdateLayeredWindow, W.BOOL, W.HWND, W.HDC,
     ctypes.POINTER(W.POINT), ctypes.POINTER(W.SIZE), W.HDC,
     ctypes.POINTER(W.POINT), W.COLORREF, ctypes.POINTER(BLENDFUNCTION), W.DWORD)
_sig(user32.SystemParametersInfoW, W.BOOL, W.UINT, W.UINT, W.LPVOID, W.UINT)
_sig(gdi32.CreateCompatibleDC, W.HDC, W.HDC)
_sig(gdi32.CreateDIBSection, W.HBITMAP, W.HDC,
     ctypes.POINTER(BITMAPINFOHEADER), W.UINT,
     ctypes.POINTER(ctypes.c_void_p), W.HANDLE, W.DWORD)
_sig(gdi32.SelectObject, W.HGDIOBJ, W.HDC, W.HGDIOBJ)


def make_dpi_aware():
    """Call before creating any window, so pixels stay crisp."""
    user32.SetProcessDPIAware()


SIZE = 0.7  # share of the screen the buddy fills; try 0.5 or 0.9


def work_area():
    """The primary screen without the taskbar."""
    area = W.RECT()
    user32.SystemParametersInfoW(0x30, 0, ctypes.byref(area), 0)
    return area


def screen_scale():
    """Largest whole-number zoom that fits, so pixels stay crisp."""
    area = work_area()
    return max(2, int(min((area.right - area.left) * SIZE / 100,
                          (area.bottom - area.top) * SIZE / 88)))


def to_bgra(canvas, scale):
    """Nearest-neighbour upscale to premultiplied BGRA."""
    src, out = canvas.data, []
    stride = canvas.width * 4
    for y in range(canvas.height):
        row = bytearray()
        for i in range(y * stride, (y + 1) * stride, 4):
            r, g, b, a = src[i:i + 4]
            row += bytes((b * a // 255, g * a // 255, r * a // 255, a)) * scale
        out.append(bytes(row) * scale)
    return b"".join(out)


class Overlay:
    def __init__(self, width, height, scale):
        self.scale = scale
        self.w, self.h = width * scale, height * scale
        # LAYERED | TRANSPARENT | TOPMOST | TOOLWINDOW | NOACTIVATE
        ex_style = 0x80000 | 0x20 | 0x8 | 0x80 | 0x08000000
        self.hwnd = user32.CreateWindowExW(
            ex_style, "STATIC", "Claude Buddy", 0x80000000,  # WS_POPUP
            0, 0, self.w, self.h, None, None, None, None)
        if not self.hwnd:
            raise ctypes.WinError(ctypes.get_last_error())
        screen = user32.GetDC(None)
        self.dc = gdi32.CreateCompatibleDC(screen)
        user32.ReleaseDC(None, screen)
        header = BITMAPINFOHEADER(ctypes.sizeof(BITMAPINFOHEADER),
                                  self.w, -self.h, 1, 32)  # top-down
        self.bits = ctypes.c_void_p()
        bitmap = gdi32.CreateDIBSection(self.dc, ctypes.byref(header), 0,
                                        ctypes.byref(self.bits), None, 0)
        if not bitmap:
            raise ctypes.WinError(ctypes.get_last_error())
        gdi32.SelectObject(self.dc, bitmap)
        self.pos = W.POINT()

    def show(self):
        """Place in the middle of the screen."""
        area = work_area()
        self.pos = W.POINT((area.left + area.right - self.w) // 2,
                           (area.top + area.bottom - self.h) // 2)
        user32.ShowWindow(self.hwnd, 8)  # SW_SHOWNA: show, don't activate
        # Re-assert topmost: NOSIZE | NOMOVE | NOACTIVATE
        user32.SetWindowPos(self.hwnd, W.HWND(-1), 0, 0, 0, 0, 0x1 | 0x2 | 0x10)

    def draw(self, canvas):
        ctypes.memmove(self.bits, to_bgra(canvas, self.scale),
                       self.w * self.h * 4)
        size, origin = W.SIZE(self.w, self.h), W.POINT(0, 0)
        blend = BLENDFUNCTION(0, 0, 255, 1)  # per-pixel alpha
        user32.UpdateLayeredWindow(
            self.hwnd, None, ctypes.byref(self.pos), ctypes.byref(size),
            self.dc, ctypes.byref(origin), 0, ctypes.byref(blend), 2)

    def hide(self):
        user32.ShowWindow(self.hwnd, 0)
