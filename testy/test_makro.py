"""Numer schowka udawany, prawdziwego schowka test nie rusza"""
import sys,ctypes,importlib.util,importlib.machinery,threading,time;sys.path[:0]=['.']
l=importlib.machinery.SourceFileLoader('pom','poemocnik.pyw');sp=importlib.util.spec_from_loader('pom',l);P=importlib.util.module_from_spec(sp);l.exec_module(P)
st=dict(n=5,t='stary')
class U: GetClipboardSequenceNumber=staticmethod(lambda:st['n'])
class W: user32=U
class C: windll=W
P.ctypes=C;P.schowek=lambda:st['t']
assert P.nowa_kopia()=='stary'            # skopiowane recznie wczesniej
def kop(): st.update(t='nowy',n=6)
threading.Timer(.2,kop).start();assert P.nowa_kopia()=='nowy'   # gra kopiuje 0,2 s po klawiszu
t=time.time();assert P.nowa_kopia() is None and time.time()-t<.7  # nic nowego: zadnej starej ceny
st['n']=7;assert P.nowa_kopia()=='nowy';print('makro OK')          # ten sam przedmiot jeszcze raz
