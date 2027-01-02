"""Ikona przy zegarze (pod strzalka w prawym dolnym rogu): klikniecie pokazuje okno, prawy przycisk otwiera menu z wylaczaniem.
Dziala we wlasnym watku i niczego sama nie zamyka: wrzuca do kolejki ('okno',None) albo ('wylacz',None)."""
import os,threading,traceback
import win32api,win32con,win32gui
K=os.path.dirname(os.path.abspath(__file__));IKONA=os.path.join(K,'dane','poemocnik.ico')
def zrob_ikone(png=None,ico=None):
    """w paczce wydania jest tylko PNG, bo wersje do 1.6 odrzucaja aktualizacje z plikiem .ico; ikone program robi sam"""
    ico=ico or IKONA;t=ico+'.nowy'
    if os.path.exists(ico): return True
    try:
        from PIL import Image
        Image.open(png or os.path.join(K,'dane','poemocnik.png')).save(t,format='ICO',sizes=[(n,n) for n in(16,20,24,32,40,48,64,128,256)]);os.replace(t,ico);return True
    except Exception: return False   # bez ikony program dziala dalej, pokaze zwykla ikone Windows
zrob_ikone()
ZNAK=win32con.WM_APP+1;OKNO,WYLACZ=1,2
class Zasobnik:
    def __init__(s,q,nazwa='Poemocnik'):
        s.q=q;s.nazwa=nazwa;s.h=0;s.gotowe=threading.Event();threading.Thread(target=s._watek,daemon=True).start()
    def _watek(s):
        try:
            s.nowy=win32gui.RegisterWindowMessage('TaskbarCreated')   # Eksplorator wystartowal od nowa i zgubil ikony
            c=win32gui.WNDCLASS();c.hInstance=win32api.GetModuleHandle(None);c.lpszClassName=f'PoemocnikZasobnik{id(s)}';c.lpfnWndProc={ZNAK:s._znak,win32con.WM_COMMAND:s._menu,win32con.WM_CLOSE:s._zamknij,win32con.WM_DESTROY:lambda *a:win32gui.PostQuitMessage(0) or 0,s.nowy:lambda *a:s._dodaj()}
            win32gui.RegisterClass(c);s.h=win32gui.CreateWindow(c.lpszClassName,s.nazwa,0,0,0,0,0,0,0,c.hInstance,None)
            b=win32api.GetSystemMetrics(win32con.SM_CXSMICON)
            try: s.ik=win32gui.LoadImage(0,IKONA,win32con.IMAGE_ICON,b,b,win32con.LR_LOADFROMFILE)
            except win32gui.error: s.ik=win32gui.LoadIcon(0,win32con.IDI_APPLICATION)
            s._dodaj();s.gotowe.set();win32gui.PumpMessages()
        except Exception: open('blad.txt','a',encoding='utf8').write(traceback.format_exc()+'\n')
        finally: s.gotowe.set()
    def _dodaj(s):
        try: win32gui.Shell_NotifyIcon(win32gui.NIM_ADD,(s.h,1,win32gui.NIF_ICON|win32gui.NIF_MESSAGE|win32gui.NIF_TIP,ZNAK,s.ik,s.nazwa))
        except win32gui.error: pass   # przy starcie z Windowsem paska moze jeszcze nie byc; TaskbarCreated doda ikone pozniej
        return 0
    def _znak(s,h,m,w,l):
        if l==win32con.WM_LBUTTONUP: s.q.put(('okno',None))
        elif l==win32con.WM_RBUTTONUP:
            n=s.menu();win32gui.SetForegroundWindow(h)   # bez tego menu nie znika po kliknieciu obok
            win32gui.TrackPopupMenu(n,win32con.TPM_RIGHTALIGN|win32con.TPM_BOTTOMALIGN|win32con.TPM_RIGHTBUTTON,*win32gui.GetCursorPos(),0,h,None);win32gui.PostMessage(h,win32con.WM_NULL,0,0);win32gui.DestroyMenu(n)
        return 0
    def menu(s):
        n=win32gui.CreatePopupMenu();win32gui.AppendMenu(n,win32con.MF_STRING,OKNO,'Pokaż okno');win32gui.AppendMenu(n,win32con.MF_SEPARATOR,0,'');win32gui.AppendMenu(n,win32con.MF_STRING,WYLACZ,'Wyłącz Poemocnika');win32gui.SetMenuDefaultItem(n,OKNO,0);return n
    def _menu(s,h,m,w,l):
        k={OKNO:'okno',WYLACZ:'wylacz'}.get(win32api.LOWORD(w))
        if k: s.q.put((k,None))
        return 0
    def _zamknij(s,h,*a): win32gui.DestroyWindow(h);return 0
    def usun(s):
        """ikona znika od razu, a nie dopiero po najechaniu mysza"""
        if not s.h: return
        h,s.h=s.h,0
        try: win32gui.Shell_NotifyIcon(win32gui.NIM_DELETE,(h,1))
        except win32gui.error: pass
        win32gui.PostMessage(h,win32con.WM_CLOSE,0,0)
