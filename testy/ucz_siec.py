# koncowe uczenie na wszystkich zrzutach (venv z torch) -> dane/siec.npz
import sys;sys.path[:0]=['testy']
import numpy as np,torch,_siec as T
a=torch.arange(len(T.y));d={'ile':3}
for i in range(3):
    m=T.ucz(a,seed=i)
    for k,v in m.state_dict().items(): d[f'{i}/{k}']=v.numpy()
np.savez('dane/siec.npz',**d);b=T.oc(m,a[:300]).numpy();np.save('testy/_kontrola.npy',b)
