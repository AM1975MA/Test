"""W38. Confronti temporanei contro il conto non modificato, a stato iniziale comune."""
from pathlib import Path
import sys,traceback
P=Path(__file__).resolve().parent
Q=P/'privato'
sys.path.insert(0,str(P.parent/'W37'))
import effetti as e
from effetti import w,np,pd,old,mp,os,metric,carica,piano,contesti,evalua,hashlib,batch,itertools,aree,gruppi
def salva(k,x,columns=None):pd.DataFrame(x,columns=columns).to_csv(P/(k+'.csv'),index=False,float_format='%.11g')
def continuano(ids,a):
    ix=a['ix'];r=ids[ix]
    assert ix[0]==0 and ((ids[1:ix[-1]+1]!=ids[:ix[-1]]).any(1).nonzero()[0]+1).tolist()==[i for i in ix[1:] if np.any(ids[i]!=ids[i-1])]
    prior=np.zeros_like(r,dtype=bool);prior[1:]=(r[1:,:,None]==r[:-1,None,:]).any(2)
    return prior&np.isfinite(a['pred'][:,0,:,0])&(a['alt'][:,None]>=0)
def copia(pl):
    return tuple(x.copy() if j in (0,1,6,7) else x for j,x in enumerate(pl))
def scambio(m,z,a,b,stop,num,base,yy):
    ctx=contesti[num];delay=ctx[2];pl=copia(piano(b,stop,ctx));end=z['mo'][-1]
    ix=a['ix'];N=len(ix);ids,wt,mode,br,cp,shock,mm,shift=pl
    dist=old.mot.mot.Distanza(m,pl,np.zeros(end+1,bool));dist.rinvio=np.full(end,delay)
    dist.begin=0;dist.snap=None;dist.states={};dist.is_review=np.zeros(end+1,bool)
    dist.is_review[ix+1]=True
    def simulate(en):
        return e.replay(m,ids,wt,mode,dist,cp,0,en,1,15,10,1,.10,shock)[:2]
    v,f=simulate(end)
    np.testing.assert_array_equal(v,base)
    assert z['keep'][f['id']].all()
    active=(wt[ix]>0)&continuano(ids,a)
    rows,cols=np.where(active&((ix[:,None]+8)<=end))
    y=np.full((N,2,3),np.nan);diag=y.copy()
    range_f=np.searchsorted(f['day'],np.arange(end+1))
    checks=restored=0
    selected={0,len(rows)//2,len(rows)-1}
    for l,(i,c) in enumerate(zip(rows,cols)):
        t=ix[i];k=t+1;val=t+8
        until=min(t+5,ix[i+1] if i+1<N else end)
        dist.begin=k;dist.snap=dist.states[k]
        other=f[range_f[k]:range_f[val]]
        ref=v[k:val+1]
        if l%17==0:
            vu,fu=simulate(val)
            assert np.array_equal(vu,ref) and np.array_equal(fu,other)
            restored+=1
        sl=np.s_[t:until,c];alt=a['alt'][i]
        assert z['keep'][alt] and not (ids[t:until]==alt).any()
        y[i,c,[0,2]]=yy[i,c,[2,1]]
        if l in selected:
            bw=wt[sl].copy()
            for u,frac in [(0,0.),(2,.5)]:
                wt[sl]=bw*frac
                assert abs((simulate(val)[0][-1]-v[val])/v[k]*1e4-y[i,c,u])<1e-8
            wt[sl]=bw
        bak=[x[sl].copy() for x in (ids,mm,shift)]
        ids[sl]=alt;mm[sl]=1.;shift[sl]=0
        vv,ff=simulate(val)
        assert vv[0]==ref[0] and vv.min()>0 and z['keep'][ff['id']].all()
        y[i,c,1]=(vv[-1]-v[val])/v[k]*1e4
        diag[i,c]=[(ff['fee'].sum()-other['fee'].sum())/v[k]*1e4,len(ff)-len(other),np.any((ff['id']==alt)&(ff['qty']>0))]
        if l in selected:
            vx,fx,*_=w.run(m,'BP',pl,val,'rinvio' if delay else 'cap_rit')
            assert np.array_equal(vx[:k+1],v[:k+1]) and np.array_equal(vx[k:],vv)
            assert np.array_equal(fx[fx['day']>=k],ff)
            checks+=1
        for x,h in zip((ids,mm,shift),bak):x[sl]=h
    assert np.isfinite(y).sum()==3*len(rows)
    return y,diag,[len(rows),checks,restored,len(f)]
def job(job):
    g,m=job;z,a,b,stop=carica(g,m)
    with np.load(e.Q/f'effetti_{g}_{m}.npz') as ar:
        base=ar['base'];yy=ar['y'];np.testing.assert_equal(ar['ix'],a['ix'])
    ys=[];ds=[];stats=[]
    for j in range(12):
        y,d,st=scambio(m,z,a,b,stop,j,base[j],yy[j])
        ys.append(y);ds.append(d);stats.append(st)
    np.savez_compressed(Q/f'valori_{g}_{m}.npz',y=ys,aux=ds,ix=a['ix'],mo=z['mo'],controlli=stats)
    row=[g,m,*np.sum(stats,axis=0)]
    print(*row,flush=True)
    return row
if __name__=='__main__':
    data=batch(job)
    if not sys.argv[1:]:salva('verifica_effetti',data,'gruppo area casi repliche_integrali ripristini ordini_base'.split())
