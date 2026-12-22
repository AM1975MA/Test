"""EQ02 · confronto su date comuni e diagnostica della selezione."""
import sys
sys.path.insert(0,'stock')
from passivi import np,pd,d,m,first,anni
from pathlib import Path
T=Path('tmp02');O=Path('eq02/out')
cfg='ABC';names=['UNICA','UO','X','E0414'];scs=['base','cost','lag','joint']
rows=[];audit=[];piani=[];shifts=[];curves=[];ret=[];signals=[]
for t in cfg:
    a=dict(np.load(T/t/'conti.npz'));rk=dict(np.load(T/t/'rank.npz'));p=dict(np.load(T/t/'pesi.npz'))
    original=np.load('tmpstock/rank.npz')
    np.testing.assert_array_equal(rk['mask'],original['mask'])
    np.testing.assert_array_equal(rk['ix'],original['ix'])
    np.testing.assert_array_equal(rk['N'][0,:,:2],rk['D'][0,:,:2])
    ticks=rk['tickers'];v=a['nav'];b=v[:,:,:,m]
    assert b.shape==(21,4,4,35)
    r=np.diff(np.log(b),axis=-1)
    ret.append(r)
    res=pd.read_csv(O/t/'conti.csv')
    g=np.expm1(r.sum(-1)/anni)
    np.testing.assert_allclose(res.cagr,g.flatten())
    c=pd.read_csv(O/t/'audit.csv')
    audit.append(dict(config=t,conti=len(c),ordini=c.ordini.sum(),errore_usd=c.err_nav.max(),piani_F7=rk['D'][0,:,6].sum(),coppie_diverse=np.any(np.sort(original['D'][0,:,:2],axis=1)!=np.sort(rk['D'][0,:,:2],axis=1),axis=1).sum(),pesi_DIN_pari=(p['din'][0]==.5).sum()))
    assert not (p['ids']==1000).any()
    for j,k in enumerate(rk['ix']):
        q=rk['D'][0,j]
        piani.append(dict(config=t,data=d[k],a=ticks[int(q[0])],b=ticks[int(q[1])],F7=q[6],din=p['din'][0,j]))
    for h,name in enumerate(names):
        ids=p['ids'][0,h];w=p['w'][0,h];al=p['alert'][0,h];ac=a['attivazioni'][0,h,0]
        changed=np.flatnonzero(np.any(np.diff(ids,axis=0)!=0,axis=1)|np.any(np.diff(w,axis=0)!=0,axis=1))+1
        for k in np.unique(np.r_[rk['ix'],changed,np.flatnonzero(al),np.flatnonzero(ac)]):
            if k<first:continue
            u1,u2=[ticks[j] if j<len(ticks) else 'USD' for j in ids[k]]
            signals.append(dict(config=t,strategia=name,seduta=d[k],piano=int(k in rk['ix']),a=u1,b=u2,peso_a=w[k,0],peso_b=w[k,1],segnale_O7=al[k],attivo_O7=ac[k]))
        for sc,s in enumerate(scs):
            z=res[(res.strategia==name)&(res.scenario==s)]
            sub=z[z.paniere>0]
            vals=g[1:,h,sc]
            delta=vals-np.expm1(ret[0][1:,h,sc].sum(-1)/anni)
            row=z.iloc[0].to_dict()
            row.update(config=t,mediana=np.median(vals),mediana_dd=sub.drawdown.median(),mediana_sharpe=sub.sharpe.median(),batte_A=(delta>1e-12).sum(),med_diff_A=np.median(delta),batte_UNICA=(vals>g[1:,0,sc]+1e-12).sum(),batte_SPY=(vals>.19612171586274751).sum(),perdite=(vals<0).sum())
            for y,lo,hi in [(2024,0,12),(2025,12,24),(2026,24,34)]:
                row['r'+str(y)]=b[0,h,sc,hi]/b[0,h,sc,lo]-1
            rows.append(row)
            for i,k in enumerate(m):
                curves.append(dict(config=t,strategia=name,scenario=s,data=d[k],nav=b[0,h,sc,i]))
allR=np.stack(ret)
boot=[]
for block in [3,6,12]:
    rng=np.random.default_rng(206001+block)
    idx=((rng.integers(0,34,size=(12000,(34+block-1)//block,1))+np.arange(block))%34).reshape(12000,-1)[:,:34]
    count=np.array([(idx==i).sum(axis=1) for i in range(34)])
    for sc,s in enumerate(scs):
        v=np.expm1(allR[:,0,:,sc]@count/anni)
        for i,t in enumerate(cfg):
            for h,name in enumerate(names):
                for l,j,ref in [(0,h,'A'),(i,0,'UNICA'),(0,0,'UNICA_A')]:
                    if (i,h)==(l,j):continue
                    delta=v[i,h]-v[l,j]
                    lo,mid,hi=np.quantile(delta,[.025,.5,.975])
                    boot.append(dict(config=t,strategia=name,scenario=s,contro=ref,blocco=block,p025=lo,mediana=mid,p975=hi,positivo=(delta>0).mean()))
for n,z in [('sintesi',rows),('curve',curves),('verifiche',audit),('scelte',piani),('intervalli',boot),('segnali',signals)]:
    pd.DataFrame(z).to_csv(O/(n+'.csv'),index=False,float_format='%.12g')
print(pd.DataFrame(audit).to_string(index=False))
z=pd.DataFrame(rows)
print(z[(z.strategia.isin(['UNICA','X']))&z.scenario.isin(['base','joint'])][['config','strategia','scenario','cagr','drawdown','sharpe','mediana','batte_A','med_diff_A','batte_UNICA','perdite','r2026']].round(5).to_string(index=False))
