import sys,os;sys.path[:0]=['.','..'];import autostart as a
f=os.path.dirname(a.folder())   # folder obok, nie sam Autostart
print('byl',a.jest(f),'wlacz',a.ustaw(True,f),'jest',a.jest(f),'wylacz',a.ustaw(False,f),'jest',a.jest(f))
