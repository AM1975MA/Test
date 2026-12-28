"""W39. Stato del conto e controfattuali locali. Dati di stima separati dagli esiti."""
from pathlib import Path
import sys,traceback
P=Path(__file__).resolve().parent
Q=P/'privato'
sys.path.insert(0,str(P.parent/'W38'))
import opportunita as o
from opportunita import e,w,np,pd,old,mp,os,metric,carica,piano,contesti,evalua,hashlib,batch,itertools,aree,gruppi,copia
def salva(k,x,columns=None):pd.DataFrame(x,columns=columns).to_csv(P/(k+'.csv'),index=False,float_format='%.11g')
def priv(k,x):pd.DataFrame(x).to_csv(Q/(k+'.csv.gz'),index=False,compression=dict(method='gzip',mtime=0))
ctx=list(itertools.product([0,2],[0,1],[0,1]))
def piani(b,stop):
    d=[]
    for base,s,att in ctx:
        pl=copia(piano(b,stop,(base,s,0)))
        pl[7][:]+=att
        d.append(pl)
    return d
def features(L,pc,med,ix,ids,keep):
    k=np.flatnonzero(keep);loc=np.full(len(keep)+2,-1);loc[k]=np.arange(len(k))
    alt=np.full((len(ix),2),-1);X=np.zeros((len(ix),2,11));Z=np.zeros((len(ix),2,7))
    ok=np.zeros((len(ix),2),bool)
    for i,t in enumerate(ix):
        s=ids[t];j=loc[s]
        u,good,r5,turn,px,ret,beta=w.features(L,pc,med,t,k)
        elig=good&(turn>=47500)&(px<=4750)&(k!=s[0])&(k!=s[1])
        if not elig.any():continue
        score=u[:,3]-.35*u[:,5];tgt=np.argmax(np.where(elig[None,:],np.stack([score,score+.5*u[:,4]]),-np.inf),axis=1)
        alt[i]=k[tgt];Z[i]=u[tgt][:,[2,3,4,5,6,7,12]]
        ok[i]=(j>=0)&good[j.clip(0)]
        X[i,:,1:]=u[j.clip(0)][:,[2,3,4,5,6,7,8,10,11,12]]
    return X,Z,ok,alt
def confronti(m,z,a,j,pl,alt,use,prior):
    end=z['mo'][-1];ix=a['ix'];N=len(ix);ids,wt,mode,br,cp,shock,mm,shift=pl
    dist=old.mot.mot.Distanza(m,pl,np.zeros(end+1,bool));dist.rinvio=np.zeros(end,int)
    dist.begin=0;dist.snap=None;dist.states={};dist.is_review=np.zeros(end+1,bool)
    dist.is_review[ix+1]=True;dist.is_review[ix]=True
    def simulate(en):
        return e.replay(m,ids,wt,mode,dist,cp,0,en,1,15,10,1,.10,shock)[:2]
    v,f=simulate(end)
    vf,ff,*_=w.run(m,'BP',pl,end,'cap_rit')
    np.testing.assert_array_equal(vf,v);np.testing.assert_array_equal(ff,f)
    assert z['keep'][f['id']].all()
    active=(wt[ix]>0)&use
    held=np.array([[u in dist.states[t][3] for u in ids[t]] for t in ix])
    nextheld=np.array([[u in dist.states[t+1][3] for u in ids[t]] for t in ix])
    rows,cols=np.where(active&((ix[:,None]+8)<=end))
    y=np.full((N,2,3),np.nan);fee=y.copy();orders=y.copy()
    range_f=np.searchsorted(f['day'],np.arange(end+1))
    checks=restored=comp=0;selected={0,len(rows)//2,len(rows)-1}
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
        sl=np.s_[t:until,c]
        bak=[x[sl].copy() for x in (ids,wt,mm,shift)]
        assert not np.isin(ids[t:until],alt[i]).any()
        ft=other['fee'].sum()
        for u in range(3):
            if u==2 and alt[i,0]==alt[i,1]:
                for mat in (y,fee,orders):mat[i,c,2]=mat[i,c,1]
                continue
            if u==0:wt[sl]=0.
            else:
                ids[sl]=alt[i,u-1];wt[sl]=bak[1];mm[sl]=1.;shift[sl]=ctx[j][2]
            vv,fx=simulate(val)
            assert vv[0]==ref[0] and vv.min()>0 and z['keep'][fx['id']].all()
            y[i,c,u]=(vv[-1]-v[val])/v[k]*1e4
            fee[i,c,u]=(fx['fee'].sum()-ft)/v[k]*1e4;orders[i,c,u]=len(fx)-len(other)
            if l in selected and u==l%2:
                vx,full,*_=w.run(m,'BP',pl,val,'cap_rit')
                assert np.array_equal(vx[:k+1],v[:k+1]) and np.array_equal(vx[k:],vv)
                assert np.array_equal(full[full['day']>=k],fx)
                checks+=1
        for x,h in zip((ids,wt,mm,shift),bak):x[sl]=h
    assert np.isfinite(y).sum()==3*len(rows)
    if not ctx[j][2]:
        ii=contesti.index((*ctx[j][:2],0))
        msk=np.isfinite(prior[ii,:,:,0])
        np.testing.assert_allclose(y[msk,:2],prior[ii][msk,:2],atol=1.e-9,rtol=0);comp=int(msk.sum())*2
    return y,fee,orders,held,nextheld,v,[len(rows),checks,restored,comp,(active&(held!=nextheld)).sum()]
def job_(pair):
    g,m=pair;z,a,b,stop=carica(g,m);L,_,pc,med=bank[m];ps=piani(b,stop)
    ids=ps[0][0];ix=a['ix'];mo=z['mo'];end=mo[-1];cut=mo[48];n=sum(ix<cut)
    X,Z,ok,alt=features(L,pc,med,ix,ids,z['keep'])
    short=features(L[:cut+63],pc[:cut],med[:cut],ix[:n],ids[:cut],z['keep'])
    for x,s in zip([X,Z,ok,alt],short):np.testing.assert_equal(x[:n],s)
    known=np.isfinite(a['pred'][:,0,:,0])
    assert np.all((ok|~known)[a['alt']>=0])
    np.testing.assert_equal(alt[a['alt']>=0,0],a['alt'][a['alt']>=0])
    use=known&(a['alt'][:,None]>=0)&ok
    assert np.isfinite(X[use]).all() and np.isfinite(Z[use.any(1)]).all() and z['keep'][alt[use.any(1)]].all()
    with np.load(o.Q/f'valori_{g}_{m}.npz') as ar:prior=ar['y']
    yy,fee,ordini,held,future,nav,stats=zip(*(confronti(m,z,a,j,pl,alt,use,prior) for j,pl in enumerate(ps)))
    pesi=np.stack([bb[1][ix] for bb in ps])
    np.savez_compressed(Q/f'dati_{g}_{m}.npz',X=X,Z=Z,alt=alt,ids=ids[ix],use=use,ix=ix,mo=mo,pesi=pesi,held=held,future=future,y=yy,fee=fee,orders=ordini,nav=nav,stats=stats)
    row=[g,m,len(ix),n,(a['alt']>=0).sum(),((alt[:,0]!=alt[:,1])&(a['alt']>=0)).sum(),*np.sum(stats,axis=0)]
    print(*row,flush=True);return row
def job(pair):
    try:return job_(pair)
    except Exception:traceback.print_exc();raise
if __name__=='__main__':
    bank={m:w.mercato(m) for m in aree}
    data=batch(job)
    if not sys.argv[1:]:salva('casi',data,'gruppo area revisioni prefisso alternative diverse casi repliche ripristini riscontri_W38 cambi_stato'.split())
