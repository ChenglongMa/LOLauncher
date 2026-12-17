import ctypes
import locale
import re
import subprocess
import time
import webbrowser
from ctypes import wintypes
from contextlib import contextmanager


def get_primary_work_area() -> tuple[int, int, int, int] | None:
    rect = wintypes.RECT()
    SPI_GETWORKAREA = 0x0030
    if ctypes.windll.user32.SystemParametersInfoW(SPI_GETWORKAREA, 0, ctypes.byref(rect), 0):
        return rect.left, rect.top, rect.right, rect.bottom
    return None


def get_window_size(hwnd: int) -> tuple[int, int] | None:
    rect = wintypes.RECT()
    if ctypes.windll.user32.GetWindowRect(wintypes.HWND(hwnd), ctypes.byref(rect)):
        return rect.right - rect.left, rect.bottom - rect.top
    return None


def is_running(process_name: str) -> int | None:
    try:
        commands = ["tasklist", "/FI", f"ImageName eq {process_name}", "/FI", "Status eq Running", "/FO", "LIST"]
        default_encoding = locale.getpreferredencoding()
        output = subprocess.check_output(commands, creationflags=subprocess.CREATE_NO_WINDOW).decode(default_encoding)
        match = re.search(r"PID:\s+(\d+)", output)
        if match:
            return int(match.group(1))
    except Exception as exc:
        print(f"Error checking if {process_name} is running: {exc}")
    return None


def is_foreground_window(pid: int) -> bool:
    foreground_window = ctypes.windll.user32.GetForegroundWindow()
    pid_foreground_window = wintypes.DWORD()
    ctypes.windll.user32.GetWindowThreadProcessId(foreground_window, ctypes.byref(pid_foreground_window))
    return pid_foreground_window.value == pid


def bring_to_foreground(pid: int) -> None:
    import mouse

    def enum_windows_proc(hwnd, lparam):
        pid_window = wintypes.DWORD()
        ctypes.windll.user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid_window))
        if pid_window.value == pid:
            ctypes.windll.user32.SetForegroundWindow(hwnd)
            ctypes.windll.user32.SetFocus(hwnd)
            mouse.click()
            return False
        return True

    callback = ctypes.WINFUNCTYPE(ctypes.c_bool, wintypes.HWND, wintypes.LPARAM)(enum_windows_proc)
    ctypes.windll.user32.EnumWindows(callback, 0)


def open_web(url: str) -> None:
    webbrowser.open(url)


@contextmanager
def instance_event(name: str = r"Local\LOLauncher.Show"):
    """Yield a nonblocking show-request check, or signal the first instance."""
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel.CreateEventW.argtypes = [wintypes.LPVOID, wintypes.BOOL, wintypes.BOOL, wintypes.LPCWSTR]
    kernel.CreateEventW.restype = wintypes.HANDLE
    kernel.SetEvent.argtypes = [wintypes.HANDLE]
    kernel.SetEvent.restype = wintypes.BOOL
    kernel.WaitForSingleObject.argtypes = [wintypes.HANDLE, wintypes.DWORD]
    kernel.WaitForSingleObject.restype = wintypes.DWORD
    kernel.CloseHandle.argtypes = [wintypes.HANDLE]
    kernel.CloseHandle.restype = wintypes.BOOL

    # Auto-reset keeps a request pending even while the first window initializes.
    handle = kernel.CreateEventW(None, False, False, name)
    error = ctypes.get_last_error()
    if not handle:
        raise ctypes.WinError(error)
    try:
        if error == 183:  # ERROR_ALREADY_EXISTS
            if not kernel.SetEvent(handle):
                raise ctypes.WinError(ctypes.get_last_error())
            yield None
            return

        def show_requested() -> bool:
            result = kernel.WaitForSingleObject(handle, 0)
            if result == 0xFFFFFFFF:  # WAIT_FAILED
                raise ctypes.WinError(ctypes.get_last_error())
            return result == 0  # WAIT_OBJECT_0

        yield show_requested
    finally:
        kernel.CloseHandle(handle)


def send_text(text: str, keyboard_module) -> None:
    keyboard_module.send("enter")
    time.sleep(0.05)
    keyboard_module.write(text)
    keyboard_module.send("enter")
