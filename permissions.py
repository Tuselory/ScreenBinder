import ctypes
import ctypes.util
import subprocess
import sys

assert sys.platform == "darwin"

iokit = ctypes.CDLL(ctypes.util.find_library("IOKit"))
iokit.IOHIDCheckAccess.argtypes = [ctypes.c_uint32]
iokit.IOHIDCheckAccess.restype = ctypes.c_uint32
iokit.IOHIDRequestAccess.argtypes = [ctypes.c_uint32]
iokit.IOHIDRequestAccess.restype = ctypes.c_bool

_HID_POST = 0
_HID_LISTEN = 1

def input_monitoring_status() -> str:
    return {0: "granted", 1: "denied"}.get(iokit.IOHIDCheckAccess(_HID_LISTEN), "unknown")

def request_input_monitoring():
    return iokit.IOHIDRequestAccess(_HID_LISTEN)

_app = ctypes.CDLL(ctypes.util.find_library("ApplicationServices"))
_app.AXIsProcessTrusted.restype = ctypes.c_bool

def accessibility_granted() -> bool:
    return _app.AXIsProcessTrusted()

def request_accessibility():
    from ApplicationServices import AXIsProcessTrustedWithOptions, kAXTrustedCheckOptionPrompt
    return AXIsProcessTrustedWithOptions({kAXTrustedCheckOptionPrompt: True})

# ---------- Automation (osascript -> System Events и т.д.) ----------
class _AEDesc(ctypes.Structure):
    _fields_ = [("descriptorType", ctypes.c_uint32), ("dataHandle", ctypes.c_void_p)]

def _fourcc(s: str) -> int:
    return int.from_bytes(s.encode("ascii"), "big")

_app.AECreateDesc.argtypes = [ctypes.c_uint32, ctypes.c_void_p, ctypes.c_long, ctypes.POINTER(_AEDesc)]
_app.AECreateDesc.restype = ctypes.c_int16
_app.AEDisposeDesc.argtypes = [ctypes.POINTER(_AEDesc)]
_app.AEDeterminePermissionToAutomateTarget.argtypes = [
    ctypes.POINTER(_AEDesc), ctypes.c_uint32, ctypes.c_uint32, ctypes.c_bool]
_app.AEDeterminePermissionToAutomateTarget.restype = ctypes.c_int32

def automation_status(bundle_id="com.apple.systemevents", ask=False) -> str:
    desc = _AEDesc()
    data = bundle_id.encode()
    _app.AECreateDesc(_fourcc("bund"), data, len(data), ctypes.byref(desc))
    try:
        r = _app.AEDeterminePermissionToAutomateTarget(
            ctypes.byref(desc), _fourcc("****"), _fourcc("****"), ask)
    finally:
        _app.AEDisposeDesc(ctypes.byref(desc))
    return {0: "granted", -1743: "denied", -1744: "not_asked",
            -600: "target_not_running"}.get(r, f"error:{r}")

tabs = {
    "input": "Privacy_ListenEvent",
    "accessibility": "Privacy_Accessibility",
    "automation": "Privacy_Automation",
}

def open_settings(which: str):
    subprocess.run(["open", f"x-apple.systempreferences:com.apple.preference.security?{tabs[which]}"])
