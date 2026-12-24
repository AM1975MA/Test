"""Additional descriptive tests, kept separate from the eight predeclared tests."""
from score11 import *
def diag(a,b,h):
    c=met(a);r=hm(h);e=met(b)
    return dict(clusterBA=c['BA'][...,1]-.5,clusterBrier=.25-c['Brier'][...,1],clusterAUC=c['AUC'][...,1]-.5,
                residualBA=c['BA'][...,2]-.5,recVsMC=r['recall'][...,3]-r['recall'][...,2],aucVsMC=e['AUC'][...,3]-e['AUC'][...,2])
rows=[]
for m in areas:
    a=load('priv11/'+m+'_scores.npz')
    arr=[a[k] for k in ('comp','ab','h')]
    base=diag(*[x.sum(0) for x in arr])
    om=[diag(*[x[np.arange(34)//12!=z].sum(0) for x in arr]) for z in range(3)]
    d=pd.read_csv('p11/stack_'+m+'.csv');d=d[d.model=='MCR']
    for L in (3,6):
        rng=np.random.default_rng(814+L)
        idx=((rng.integers(0,34,size=(10000,(34+L-1)//L))[:,:,None]+np.arange(L))%34).reshape(10000,-1)[:,:34]
        count=np.zeros((10000,34));np.add.at(count,(np.arange(10000)[:,None],idx),1)
        draws=diag(*[(count@x.reshape(34,-1)).reshape(10000,*x.shape[1:]) for x in arr])
        for k,b in draws.items():
            lo,hi=np.nanquantile(b,[.025/6,1-.025/6]);oo=[x[k] for x in om]
            rows.append(dict(area=m,metric=k,L=L,adv=base[k],lo=lo,hi=hi,undefined=sum(~np.isfinite(b)),omit24=oo[0],omit25=oo[1],omit26=oo[2],
                             negative_B=(d.B<0).sum(),negative_R=(d.R<0).sum()))
write(rows,'exploratory')
