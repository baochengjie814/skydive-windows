"""Official Windows Skydive bridge. Tool contract inspired by MiG-NJU/MiniSkydive."""
import ctypes as c
import pathlib
import subprocess
import threading
import time
import psutil
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("skydive-windows")
helper = pathlib.Path(__file__).with_name("SkydiveInput.exe")
lock = threading.Lock()

class Launch(c.Structure):
    _fields_ = [
        ("size", c.c_ulong), ("mask", c.c_ulong), ("owner", c.c_void_p),
        ("verb", c.c_wchar_p), ("file", c.c_wchar_p), ("args", c.c_wchar_p),
        ("cwd", c.c_wchar_p), ("show", c.c_int), ("instance", c.c_void_p),
        ("ids", c.c_void_p), ("cls", c.c_wchar_p), ("key", c.c_void_p),
        ("hotkey", c.c_ulong), ("icon", c.c_void_p), ("process", c.c_void_p)
    ]

def launch(goal):
    if not any(p.info['name'] == 'Skydive.exe' for p in psutil.process_iter(['name'])):
        subprocess.Popen(["explorer.exe", r"shell:AppsFolder\OpenAI.Codex_2p2nqsd0c76g0!Skydive"])
        time.sleep(3)
    info = Launch(c.sizeof(Launch), 0x40 | 0x100, None, "runas", str(helper),
                  subprocess.list2cmdline([goal]), str(helper.parent), 0)
    if not c.windll.shell32.ShellExecuteExW(c.byref(info)):
        raise c.WinError()
    handle = c.c_void_p(info.process)
    try:
        if c.windll.kernel32.WaitForSingleObject(handle, 52000) != 0:
            raise TimeoutError("Unknown submission state. Check Skydive. Do not retry.")
        result = c.c_ulong()
        if not c.windll.kernel32.GetExitCodeProcess(handle, c.byref(result)):
            raise c.WinError()
        return result.value
    finally:
        c.windll.kernel32.CloseHandle(handle)

@mcp.tool()
def computer_delegate(goal: str) -> str:
    """Send one authorized task to official Windows Skydive. Shares screen and uses quota.
    Use only when requested. Check the target independently. Never automatically resubmit."""
    if not goal.strip() or len(goal.encode("utf-16-le")) > 3000 or not goal.isprintable():
        raise ValueError("Use 1–1500 printable UTF-16 units on one line.")
    if not lock.acquire(False):
        raise RuntimeError("Busy")
    try:
        code = launch(goal)
    finally:
        lock.release()
    if code == 1:
        return "Skydive started and may still be running. Check the target or use Stop."
    if code == 2:
        return "Skydive showed then hid Stop. Verify the target independently."
    reason = {
        10:"Open one official Skydive instance first.", 11:"Unexpected executable path.",
        12:"Open the Skydive floating bar and finish setup first.",
        14:"Already running.", 16:"Editor unavailable.", 17:"Unexpected editor.",
        18:"Existing draft preserved.", 19:"Invalid goal.", 20:"No focus or existing draft.",
        21:"Draft verification failed. Enter was not pressed.", 22:"Enter sent but start unconfirmed."
    }.get(code, "Check the Skydive window and task state.")
    raise RuntimeError(f"{code}: {reason} Do not retry automatically.")

if __name__ == "__main__":
    mcp.run(transport="stdio")
