import torch,numpy as np,sys,time
import torch.nn as nn,torch.nn.functional as F
torch.manual_seed(0);torch.set_num_threads(8)
d=np.load('testy/_kand2.npz');X=torch.tensor(d['X']).permute(0,3,1,2).float()/255;y=torch.tensor(d['y']).float();f=d['f']
try: extra=set(map(int,open('testy/_dodatkowe.txt').read().split()))
except Exception: extra=set()
for i in extra: y[i]=1
pom=torch.zeros(len(y),dtype=bool)
# grupy: te same ekspedycje razem
G=[['yf9u6y','df4agu','lxs47s'],['1x0r4q','9dmyn7','8icmcm'],['6r8zo7','q9si7m'],['8ucywz','1ufk14'],['vv93dq','en6olj'],['y818yx','1lqnjh'],['7csb4u','97fum5','dqd8mz'],['3xbcgw','rr50of','efxhdm','hnc5r7'],['2tods2','enae7t','sewz7i'],[a for a in set(f) if a.startswith('17984603') or a=='1798460270' or a=='1798460297'],['1798460847','1798460867','1798460882']]
class N(nn.Module):
    def __init__(s):
        super().__init__();s.c1=nn.Conv2d(3,16,3);s.c2=nn.Conv2d(16,32,3);s.c3=nn.Conv2d(32,48,3);s.l1=nn.Linear(48*2*2,48);s.l2=nn.Linear(48,1);s.d=nn.Dropout(.3)
    def forward(s,x):
        x=F.max_pool2d(F.relu(s.c1(x)),2);x=F.max_pool2d(F.relu(s.c2(x)),2);x=F.max_pool2d(F.relu(s.c3(x)),2);return s.l2(s.d(F.relu(s.l1(x.flatten(1)))))[:,0]
def nor(x): return (x-x.mean((1,2,3),keepdim=True))/(x.std((1,2,3),keepdim=True)+.04)
def aug(x):
    n=len(x);a=(torch.rand(n)-.5)*.5;s=torch.exp((torch.rand(n)-.5)*.7);r=torch.exp((torch.rand(n)-.5)*.35);sh=(torch.rand(n)-.5)*.4;t=(torch.rand(n,2)-.5)*.2
    A=torch.stack([torch.stack([torch.cos(a)*s*r,-torch.sin(a)*s+sh,t[:,0]],1),torch.stack([torch.sin(a)*s,torch.cos(a)*s/r,t[:,1]],1)],1)
    x=F.grid_sample(x,F.affine_grid(A,x.shape,align_corners=False),align_corners=False,padding_mode='reflection')
    x=x*torch.exp((torch.rand(n,3,1,1)-.5)*.6)*torch.exp((torch.rand(n,1,1,1)-.5)*.8)
    return (x+torch.randn_like(x)*torch.rand(n,1,1,1)*.05).clamp(0,1)
def ucz(tr,kroki=900,seed=0):
    torch.manual_seed(seed);m=N();o=torch.optim.AdamW(m.parameters(),2e-3,weight_decay=1e-2);sch=torch.optim.lr_scheduler.OneCycleLR(o,4e-3,kroki)
    P=tr[y[tr]>0];Q=tr[y[tr]==0];tw=torch.ones(len(Q))
    for k in range(kroki):
        if k in(300,500,700):
            m.eval()
            with torch.no_grad(): p=torch.sigmoid(torch.cat([m(nor(X[b])) for b in Q.split(2000)]));tw=.05+p*8
            m.train()
        i=P[torch.randint(len(P),(48,))];j=Q[torch.multinomial(tw,144)];b=torch.cat([i,j]);l=F.binary_cross_entropy_with_logits(m(nor(aug(X[b]))),y[b]);o.zero_grad();l.backward();o.step();sch.step()
    return m.eval()
def oc(m,i):
    with torch.no_grad(): return torch.cat([m(nor(X[b])) for b in i.split(2000)])
if __name__=='__main__':
    q=torch.zeros(len(y));t=time.time()
    for g in G:
        te=torch.tensor(np.nonzero(np.isin(f,g))[0]);tr=torch.tensor(np.nonzero(~np.isin(f,g))[0]);q[te]=sum(oc(ucz(tr,seed=s),te) for s in(0,1))/2;print(g[0],round(time.time()-t),flush=True)
    q=q.numpy();np.save('testy/_q.npy',q);Y=y.numpy()>0
    for t in(-3,-2,-1,0,1,2,3): print(t,'znalezione',(q[Y]>t).sum(),'/',Y.sum(),'falszywe',(q[~Y]>t).sum())
