"""Confronti congelati e diagnostica. Nessun input da questo script risale al selettore."""
from selettore import *
base=pd.read_csv(R/'conti.csv');df=base[base.scenario=='base'].copy()
w=pd.read_csv(R/'mesi_log.csv.gz');logs=w[w.scenario=='base'].set_index(['paniere','variante','modello']).iloc[:,1:]
dates=pd.DatetimeIndex(np.load('tmp12/prices_TR.npz')['dates']);mo=np.flatnonzero(~dates.to_period('M').duplicated())
fold=pd.read_csv(R/'fold.csv');o=fold[fold.scelta>=0].index[0]
assert o==26 and len(mo)==83
tests=[('NE1','ML0'),('NE1','A'),('NE1','C'),('NE1','ME1'),('NL0','ML0'),('RL0','ML0'),('SL0','RL0'),('SE1','RE1'),('NE1','NL1'),('NE0','NL0'),('NE1','NE0'),('NL1','NL0'),('NL1','A'),('NL0','A'),('RL0','A'),('A','A_noF7'),('C','C_noF7'),('CM','CM_noF7'),('C','CM'),('C_noF7','CM_noF7'),('C_P','A_P'),('NE1','A_P'),('NL1','A_P'),('NE1','NE1'),('NL1','NL1'),('A','A'),('C','C')]
recs=[]
for start,col,dr in [(o,'esterno','dd_esterno'),(0,'cagr','calo')]:
    m=82-start
    dt=(dates[-1]-dates[mo[start]]).days/365.2425
    def cg(x):return np.expm1(x.sum(-1)/dt)*100
    def get(a,b):return df[(df.variante==a)&(df.modello==b)].set_index('paniere').sort_index()
    vals=[];data=[]
    for a,b in tests:
        ma='U-A';mb='UNICA' if a==b else ma
        va=get(a,ma);vb=get(b,mb)
        d=va[col]-vb[col];dd=va[dr]-vb[dr]
        x=logs.loc[(0,a,ma)].values[start:];y=logs.loc[(0,b,mb)].values[start:]
        assert abs(cg(x)-va.loc[0,col])<1e-8 and abs(cg(y)-vb.loc[0,col])<1e-8
        vals.append((x,y))
        data.append(dict(mesi=m,nuovo=a,riferimento=b,gestione=mb,cagr=va.loc[0,col],base=vb.loc[0,col],delta=d[0],dd_extra=dd[0],vinti=int((d[1:]>1e-8).sum()),pari=int((d[1:].abs()<=1e-8).sum()),mediana=d[1:].median(),vinti_dd=int(((d[1:]>1e-8)&(dd[1:]<=1)).sum()),senza3=100*np.expm1(np.sort(x-y)[:-3].sum()),mesi_vinti=int((x>y+1e-12).sum())))
    rng=np.random.default_rng(208);B=12000
    ii=(rng.integers(0,m,(B,(m+5)//6,1))+np.arange(6))%m;ii=ii.reshape(B,-1)[:,:m]
    dtboot=np.column_stack([cg(x[ii])-cg(y[ii]) for x,y in vals])
    mu=np.array([v['delta'] for v in data]);sd=dtboot.std(0)
    critical=np.quantile(np.max(abs(dtboot-mu)/np.maximum(sd,1e-8),axis=1),.95)
    for i,rec in enumerate(data):
        rec.update(basso=mu[i]-critical*sd[i],alto=mu[i]+critical*sd[i],critico=critical);recs.append(rec)
contr=pd.DataFrame(recs);contr.to_csv(R/'confronti.csv',index=False)
print(contr[contr.mesi==56].drop(columns=['critico']).round(2).to_string(index=False))
z=base[base.paniere==0].copy()
for c in ['esterno','dd_esterno','cagr','calo']:
    z=z.merge(base[base.paniere!=0].groupby(['variante','modello','scenario'])[c].median().rename(c+'_med'),on=['variante','modello','scenario'])
z.to_csv(R/'sintesi.csv',index=False)
# Controllo locale disponibile solo DOPO le scelte. Aggiunge l'esito di settembre se maturo al termine.
p=dict(np.load(R/'piani.npz'));d,names,x=source('TR');offset=d.get_loc(dates[0]);f=pd.read_csv(R/'ic.csv')
b=np.load(F/'corrette/TR.npz');op=b['open'][offset:offset+len(dates)]
def orders(key,i=0):
    a=p[key];return a[a[:,0]==i,1:4]
def compare(a,b,i):
    v=orders(a,i);u=orders(b,i);j=np.union1d(v[:,0],u[:,0])
    x=v[v[:,0].searchsorted(j,'right')-1,1:];y=u[u[:,0].searchsorted(j,'right')-1,1:]
    ch=np.any(np.sort(x,axis=1)!=np.sort(y,axis=1),1)
    end=np.r_[j[1:],len(dates)-1]
    def yld(ix):return (op[end[:,None],ix]/op[j[:,None],ix]-1).mean(1)
    spread=(yld(x)-yld(y))*100
    return pd.DataFrame(dict(nuovo=a,rif=b,paniere=i,inizio=dates[j],fine=dates[end],cambio=ch,punti=spread,esterno=j>=mo[o]))
local=pd.concat([compare(a,b,i) for a,b in tests if a in p and b in p and a!=b for i in p['rep']],ignore_index=True)
local.to_csv(R/'locale.csv.gz',index=False)
g=local[(local.paniere==0)&local.esterno&local.cambio].groupby(['nuovo','rif']).punti.agg(['size','count','mean',lambda z:(z>0).sum()]);print(g);g.to_csv(R/'cambi.csv')
# Maturazione separata del test IC mensile. Non si aggiungono date al training.
out=[]
for k in range(o,82):
    h=offset+mo[k]+1
    if h+21>=offset+len(dates)-1:continue
    ok,xx,mom=features(x[h-127:h]);z=x[h+21]-x[h];keep=ok&np.isfinite(z)
    if keep.sum()<=10:continue
    beta=p['beta'][fold.iloc[:k].n_fit.ge(12).sum()]
    best=int(fold.scelta[k]);assert best in (0,1,2)
    y=rank(z[keep]);mom=np.nan_to_num(mom,nan=-1e9)
    vals=[ic(v[keep],y) for v in [mom,xx@beta[:9,1],xx@beta[:9,best]]]
    if k<len(f):
        np.testing.assert_allclose(vals,f.iloc[k,[5,7,6+best]].to_numpy(float),atol=1e-10)
    out.append([d[h],d[h+21],*vals])
q=pd.DataFrame(out,columns='data fine MOM R N'.split());q.to_csv(R/'ic_esterno.csv',index=False);print(q.mean(numeric_only=True))
print('verifiche',len(base),base.errore.max(),base.senza_obs.max())
