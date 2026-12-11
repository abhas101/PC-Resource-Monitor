"""Per-user Windows startup registration."""
import sys

def configure_startup(enabled: bool):
    if sys.platform != 'win32': raise OSError('Windows startup configuration is only available on Windows.')
    import winreg
    from pathlib import Path
    if getattr(sys,'frozen',False): command=f'"{sys.executable}" --start-minimized'
    else:
        root=Path(__file__).resolve().parents[2]
        command=f'"{sys.executable}" "{root / "run.py"}" --start-minimized'
    key=winreg.OpenKey(winreg.HKEY_CURRENT_USER,r'Software\Microsoft\Windows\CurrentVersion\Run',0,winreg.KEY_SET_VALUE)
    try:
        if enabled: winreg.SetValueEx(key,'PCResourceMonitor',0,winreg.REG_SZ,command)
        else:
            try: winreg.DeleteValue(key,'PCResourceMonitor')
            except FileNotFoundError: pass
    finally: winreg.CloseKey(key)
