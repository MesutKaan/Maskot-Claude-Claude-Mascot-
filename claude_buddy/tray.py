"""Notification-area icon. Runs its own Win32 message loop on its own thread."""
import ctypes
import threading
from ctypes import wintypes as W

from .events import Event

LRESULT = ctypes.c_ssize_t
WNDPROC = ctypes.WINFUNCTYPE(LRESULT, W.HWND, W.UINT, W.WPARAM, W.LPARAM)


class WNDCLASS(ctypes.Structure):
    _fields_ = [("style", W.UINT), ("lpfnWndProc", WNDPROC),
                ("cbClsExtra", ctypes.c_int), ("cbWndExtra", ctypes.c_int),
                ("hInstance", W.HINSTANCE), ("hIcon", W.HICON),
                ("hCursor", W.HANDLE), ("hbrBackground", W.HBRUSH),
                ("lpszMenuName", W.LPCWSTR), ("lpszClassName", W.LPCWSTR)]


class NOTIFYICONDATA(ctypes.Structure):
    _fields_ = [("cbSize", W.DWORD), ("hWnd", W.HWND), ("uID", W.UINT),
                ("uFlags", W.UINT), ("uCallbackMessage", W.UINT),
                ("hIcon", W.HICON), ("szTip", W.WCHAR * 128),
                ("dwState", W.DWORD), ("dwStateMask", W.DWORD),
                ("szInfo", W.WCHAR * 256), ("uVersion", W.UINT),
                ("szInfoTitle", W.WCHAR * 64), ("dwInfoFlags", W.DWORD),
                ("guidItem", ctypes.c_byte * 16), ("hBalloonIcon", W.HICON)]


def start(sink):
    threading.Thread(target=_run, args=(sink,), daemon=True).start()


def _run(sink):
    user32 = ctypes.WinDLL("user32")
    shell32 = ctypes.WinDLL("shell32")
    kernel32 = ctypes.WinDLL("kernel32")

    def sig(func, restype, *argtypes):
        func.restype, func.argtypes = restype, argtypes

    sig(kernel32.GetModuleHandleW, W.HMODULE, W.LPCWSTR)
    sig(user32.DefWindowProcW, LRESULT, W.HWND, W.UINT, W.WPARAM, W.LPARAM)
    sig(user32.RegisterClassW, W.ATOM, ctypes.POINTER(WNDCLASS))
    sig(user32.CreateWindowExW, W.HWND, W.DWORD, W.LPCWSTR, W.LPCWSTR,
        W.DWORD, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int,
        W.HWND, W.HMENU, W.HINSTANCE, W.LPVOID)
    sig(user32.LoadIconW, W.HICON, W.HINSTANCE, W.LPVOID)
    sig(user32.CreatePopupMenu, W.HMENU)
    sig(user32.AppendMenuW, W.BOOL, W.HMENU, W.UINT, ctypes.c_size_t, W.LPCWSTR)
    sig(user32.GetCursorPos, W.BOOL, ctypes.POINTER(W.POINT))
    sig(user32.SetForegroundWindow, W.BOOL, W.HWND)
    sig(user32.TrackPopupMenu, ctypes.c_int, W.HMENU, W.UINT, ctypes.c_int,
        ctypes.c_int, ctypes.c_int, W.HWND, W.LPVOID)
    sig(user32.DestroyMenu, W.BOOL, W.HMENU)
    sig(user32.GetMessageW, W.BOOL, ctypes.POINTER(W.MSG), W.HWND,
        W.UINT, W.UINT)
    sig(user32.DispatchMessageW, LRESULT, ctypes.POINTER(W.MSG))
    sig(shell32.Shell_NotifyIconW, W.BOOL, W.DWORD,
        ctypes.POINTER(NOTIFYICONDATA))

    actions = {1: "test", 2: "settings", 3: "quit"}

    def proc(hwnd, msg, wparam, lparam):
        # 0x8001 = our icon message; 0x202 left click, 0x205 right click
        if msg == 0x8001 and lparam == 0x202:
            sink(Event("settings", "tray"))
        elif msg == 0x8001 and lparam == 0x205:
            menu = user32.CreatePopupMenu()
            for ident, label in ((1, "Test"), (2, "Ayarlar"), (3, "Çıkış")):
                user32.AppendMenuW(menu, 0, ident, label)
            point = W.POINT()
            user32.GetCursorPos(ctypes.byref(point))
            user32.SetForegroundWindow(hwnd)  # lets the menu close properly
            choice = user32.TrackPopupMenu(menu, 0x100 | 0x2, point.x, point.y,
                                           0, hwnd, None)
            user32.DestroyMenu(menu)
            if choice in actions:
                sink(Event(actions[choice], "tray"))
        return user32.DefWindowProcW(hwnd, msg, wparam, lparam)

    wndproc = WNDPROC(proc)
    instance = kernel32.GetModuleHandleW(None)
    cls = WNDCLASS(lpfnWndProc=wndproc, hInstance=instance,
                   lpszClassName="ClaudeBuddyTray")
    user32.RegisterClassW(ctypes.byref(cls))
    hwnd = user32.CreateWindowExW(0, cls.lpszClassName, "Claude Buddy", 0,
                                  0, 0, 0, 0, None, None, instance, None)
    data = NOTIFYICONDATA(cbSize=ctypes.sizeof(NOTIFYICONDATA), hWnd=hwnd,
                          uID=1, uFlags=0x1 | 0x2 | 0x4,
                          uCallbackMessage=0x8001,
                          hIcon=user32.LoadIconW(None, ctypes.c_void_p(32512)),
                          szTip="Claude Buddy")
    shell32.Shell_NotifyIconW(0, ctypes.byref(data))
    message = W.MSG()
    while user32.GetMessageW(ctypes.byref(message), None, 0, 0) > 0:
        user32.DispatchMessageW(ctypes.byref(message))


def remove():
    """Delete the icon on exit so no ghost stays in the tray."""
    user32 = ctypes.WinDLL("user32")
    shell32 = ctypes.WinDLL("shell32")
    user32.FindWindowW.restype = W.HWND
    hwnd = user32.FindWindowW("ClaudeBuddyTray", None)
    if hwnd:
        data = NOTIFYICONDATA(cbSize=ctypes.sizeof(NOTIFYICONDATA),
                              hWnd=hwnd, uID=1)
        shell32.Shell_NotifyIconW(2, ctypes.byref(data))
