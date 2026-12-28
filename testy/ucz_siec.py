# koncowe uczenie na wszystkich zrzutach i ekranach (venv z torch). Najpierw kandydaci_ekrany.py -> testy/_kand3.npz
# potem rownolegle: ucz_siec.py 0, 1, 2, a na koncu: ucz_siec.py zloz -> dane/siec.npz
import sys;sys.path[:0]=['testy']
import numpy as np
if sys.argv[1]=='zloz':
    d={'ile':3}
    for i in range(3): z=np.load(f'testy/_s{i}.npz');d.update({f'{i}/{k}':z[k] for k in z.files if k!='kontrola'})
    np.savez('dane/siec.npz',**d);np.save('testy/_kontrola.npy',np.load('testy/_s2.npz')['kontrola']);sys.exit()
import torch,_siec as T
torch.set_num_threads(3);i=int(sys.argv[1]);b=np.load('testy/_kand3.npz');by=b['y'];uc=(by|(np.random.default_rng(i).random(len(by))<.3))&(b['e']<4)
stare=T.X[:300];T.X=torch.cat([T.X,torch.tensor(b['X'][uc]).permute(0,3,1,2).float()/255]);T.y=torch.cat([T.y,torch.tensor(by[uc]).float()])
m=T.ucz(torch.arange(len(T.y)),seed=i)
with torch.no_grad(): k=m(T.nor(stare)).numpy()
np.savez(f'testy/_s{i}.npz',kontrola=k,**{a:v.numpy() for a,v in m.state_dict().items()});print(i,'gotowe')
