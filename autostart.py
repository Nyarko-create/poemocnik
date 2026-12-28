"""Skrot w folderze Autostart. Python ze Sklepu Microsoft zapisuje w AppData do wlasnej kopii,
dlatego skrot tworzy Eksplorator Windows, a nie ten program."""
import os,time
NAZWA='PoE2 Pomocnik.lnk';K=os.path.dirname(os.path.abspath(__file__))
def folder(): return os.path.join(os.environ['APPDATA'],r'Microsoft\Windows\Start Menu\Programs\Startup')
def jest(f=None): return os.path.exists(os.path.join(f or folder(),NAZWA))
def ustaw(wl,f=None):
    import pythoncom,win32com.client
    from win32com.client import Dispatch
    f=f or folder();s=os.path.join(f,NAZWA);q=lambda x:x.replace("'","''")
    ps=(f"$l=(New-Object -ComObject WScript.Shell).CreateShortcut('{q(s)}');$l.TargetPath='{q(os.path.join(K,'Start.bat'))}';$l.WorkingDirectory='{q(K)}';$l.WindowStyle=7;$l.Save()" if wl else f"Remove-Item -LiteralPath '{q(s)}'")
    import base64;kod=base64.b64encode(ps.encode('utf-16-le')).decode()
    pythoncom.CoInitialize()
    try:
        import win32com.client as w
        ok=w.Dispatch('Shell.Application').Windows();h=ok.FindWindowSW(0,0,8,0,1)   # pulpit, czyli Eksplorator
        h.Document.Application.ShellExecute('powershell.exe','-NoProfile -WindowStyle Hidden -EncodedCommand '+kod,'','open',0)
    except Exception: return False
    finally: pythoncom.CoUninitialize()
    for _ in range(50):
        if jest(f)==bool(wl): return True
        time.sleep(.15)
    return False
