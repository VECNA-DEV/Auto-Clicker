import time
import threading
import ctypes
from ctypes import wintypes
import sys
import os
import keyboard

# --- Hardware Level Simulation via ctypes ---
user32 = ctypes.windll.user32
kernel32 = ctypes.windll.kernel32

WH_MOUSE_LL = 14
WM_LBUTTONDOWN = 0x0201
WM_LBUTTONUP = 0x0202
WM_MBUTTONDOWN = 0x0207
WM_MOUSEMOVE = 0x0200
WM_MOUSEWHEEL = 0x020A
LLMHF_INJECTED = 0x01
MOUSEEVENTF_LEFTDOWN = 0x0002
MOUSEEVENTF_LEFTUP = 0x0004
MAGIC_EXTRA_INFO = 1337  # Unique signature to completely tag our script's clicks

class MSLLHOOKSTRUCT(ctypes.Structure):
    _fields_ = [
        ("pt", wintypes.POINT),
        ("mouseData", wintypes.DWORD),
        ("flags", wintypes.DWORD),
        ("time", wintypes.DWORD),
        ("dwExtraInfo", ctypes.c_size_t)  # Critical for 64-bit compatibility
    ]

LRESULT = wintypes.LPARAM
HOOKPROC = ctypes.WINFUNCTYPE(LRESULT, ctypes.c_int, wintypes.WPARAM, wintypes.LPARAM)

user32.SetWindowsHookExW.argtypes = [ctypes.c_int, HOOKPROC, wintypes.HINSTANCE, wintypes.DWORD]
user32.SetWindowsHookExW.restype = wintypes.HHOOK

user32.CallNextHookEx.argtypes = [wintypes.HHOOK, ctypes.c_int, wintypes.WPARAM, wintypes.LPARAM]
user32.CallNextHookEx.restype = LRESULT

kernel32.GetModuleHandleW.argtypes = [wintypes.LPCWSTR]
kernel32.GetModuleHandleW.restype = wintypes.HINSTANCE

user32.mouse_event.argtypes = [wintypes.DWORD, wintypes.DWORD, wintypes.DWORD, wintypes.DWORD, ctypes.c_size_t]

# --- State Management ---
cps = 7
delay = 1.0 / cps
is_holding_physical = False
combat_mode = False

# 1. KILL SWITCH MODULE
def emergency_kill():
    print("\n[!!!] KILL SWITCH ACTIVATED. DESTROYING SCRIPT.", flush=True)
    os._exit(0) # Absolute instant termination

keyboard.add_hotkey('ctrl+p', emergency_kill)

# 2. SEAMLESS COMBAT TOGGLE MODULE
# The toggle is now handled directly inside the C-level mouse hook via Middle-Click (Scroll Wheel)

# --- Core Loop ---
def click():
    user32.mouse_event(MOUSEEVENTF_LEFTDOWN, 0, 0, 0, MAGIC_EXTRA_INFO)
    user32.mouse_event(MOUSEEVENTF_LEFTUP, 0, 0, 0, MAGIC_EXTRA_INFO)

def autoclicker_loop():
    global is_holding_physical, combat_mode
    while True:
        if combat_mode and is_holding_physical:
            click()
            time.sleep(delay)
        else:
            time.sleep(0.01)

# --- Kernel-Level Mouse Isolation ---
def low_level_mouse_handler(nCode, wParam, lParam):
    global is_holding_physical, combat_mode
    
    try:
        if nCode >= 0:
            if wParam == WM_MOUSEMOVE or wParam == WM_MOUSEWHEEL:
                return user32.CallNextHookEx(0, nCode, wParam, lParam)
                
            struct = ctypes.cast(lParam, ctypes.POINTER(MSLLHOOKSTRUCT)).contents
            
            if struct.dwExtraInfo == MAGIC_EXTRA_INFO or (struct.flags & LLMHF_INJECTED):
                return user32.CallNextHookEx(0, nCode, wParam, lParam)
                
            # --- MIDDLE MOUSE COMBAT TOGGLE ---
            if wParam == WM_MBUTTONDOWN:
                combat_mode = not combat_mode
                if combat_mode:
                    print("\n[!] COMBAT MODE: ON (Left-Click will now Autoclick)", flush=True)
                else:
                    print("\n[!] COMBAT MODE: OFF (Left-Click will now Mine normally)", flush=True)
                
            if wParam == WM_LBUTTONDOWN:
                is_holding_physical = True
            elif wParam == WM_LBUTTONUP:
                is_holding_physical = False
    except Exception:
        pass 

    return user32.CallNextHookEx(0, nCode, wParam, lParam)

def hook_thread():
    hook_proc = HOOKPROC(low_level_mouse_handler)
    h_mod = kernel32.GetModuleHandleW(None)
    hook_id = user32.SetWindowsHookExW(WH_MOUSE_LL, hook_proc, h_mod, 0)
    
    msg = wintypes.MSG()
    while user32.GetMessageW(ctypes.byref(msg), 0, 0, 0) > 0:
        user32.TranslateMessage(ctypes.byref(msg))
        user32.DispatchMessageW(ctypes.byref(msg))

if __name__ == "__main__":
    print("=== PRO AUTOCLICKER ===", flush=True)
    print("Kill Switch: Press [CTRL+P] manually to INSTANTLY destroy the script", flush=True)
    print("Toggle: Press the MIDDLE MOUSE BUTTON (Scroll Wheel) to switch between Combat/Mining", flush=True)
    print("Speed: 7 CPS", flush=True)
    print("----------------------------", flush=True)
    print("\n[!] COMBAT MODE: OFF (Left-Click will now Mine normally)", flush=True)

    t1 = threading.Thread(target=autoclicker_loop, daemon=True)
    t1.start()

    t2 = threading.Thread(target=hook_thread, daemon=True)
    t2.start()

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        emergency_kill()
