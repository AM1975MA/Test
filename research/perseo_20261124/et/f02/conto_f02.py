"""F02. Per ogni ramo il conto operativo si esegue in continuità con la propria cassa."""
from pathlib import Path
import numpy as np,pandas as pd,sys,os,time,itertools,hashlib
root=Path.cwd()
sys.path.insert(0,str(root/'W31'))
import conti31 as mot
from conti31 import conto,mp,groups,M
Q=root/'F02/privato'
models=['R','RA','L','LA','PRIMO','SECONDO','DUE']
options=list(itertools.product([0,1],repeat=4)) # pesi, esposizione, stop, rientro
def scores(v,mo,days,omit=0):
    """Assegna il punteggio soltanto sui segmenti precedenti la barriera."""
    sc=np.zeros((len(v),len(mo)-1))
    for j in range(25,len(mo)-1):
        a,b=max(0,j-37),j-1;assert mo[j]-mo[b]>=18
        y=v[:,mo[a]:mo[b]+1];nd=(days[mo[b]]-days[mo[a]]).days
        if omit:
            i=(a+b-6)//2;l,r=mo[i],mo[i+6]
            y=np.hstack([v[:,mo[a]:l+1],v[:,r+1:mo[b]+1]*(v[:,l:l+1]/v[:,r:r+1])])
            nd-=(days[r]-days[l]).days
        ret=y[:,1:]/y[:,:-1]-1
        loss=1.-(y/np.maximum.accumulate(y,1)).min(1)
        ca=((y[:,-1]/y[:,0])**(365.2425/nd)-1)/np.maximum(loss,1.e-12)
        so=ret.mean(1)*np.sqrt(252)/np.maximum(1.e-12,np.sqrt((np.minimum(0.,ret)**2).mean(1)))
        sc[:,j]=np.clip(ca,-5,5)+.5*np.clip(so,-5,5)
    return sc
def gate(v,mo,omit=False):
    r=v[:,:2,:,mo[1:]]/v[:,:2,:,mo[:-1]]-1.
    diff=r[:,0]-r[:,1];pred=np.full_like(diff,np.nan)
    for j in range(25,len(mo)-1):
        a,b=max(0,j-37),j-1
        ix=np.arange(a,b)
        if omit:
            h=(a+b-6)//2;ix=ix[(ix<h)|(ix>=h+6)]
        assert mo[ix[-1]+1]<=mo[j]-18
        pred[...,j]=diff[...,ix].mean(-1)
    return pred
def settings(pl,c,omit):
    pari,cut,s,r=options[c];ids,wt,mode,br,cp,sh=pl
    w=wt.copy()
    if pari:
        elig=(w>0).all(1);w[elig]=w[elig].sum(1)[:,None]/2
    if cut:w*=.75
    w[omit,1]=0.
    return ids,w,mode,br,cp,sh,np.full(len(w),.85 if s else 1.),np.full(len(w),r,int)
def specs(sc,omit=False):
    out={};ar=np.arange(len(sc))
    def choose(pos):
        pos=np.asarray(pos).reshape(-1);return pos[sc[pos].argmax(0)]
    ix=ar.reshape(7,3,16)
    for h,k in enumerate(models):
        for j,t in enumerate('CKG'):
            label=k+'_'+t+'_'
            if not omit:
                out[label+'F']=np.full(sc.shape[1],ix[h,j,0])
                out[label+'T']=ix[h,j,0]+choose(ix[0,0])%16
            out[label+'R']=choose(ix[h,j])
    for j,t in enumerate('CKG'):
        out['MIX_'+t+'_R']=choose(ix[:4,j])
    if not omit:
        for h in [0,6]:
            for code,mask in zip('WESD',np.array(options).T):
                for val in [0,1]:
                    p=choose(ix[h,0,mask==val])
                    out[models[h]+'_'+code+str(val)]=p
                    if val==0:out[models[h]+'_'+code+'T']=p+int(np.flatnonzero(mask)[0])
    return out
def construct(plans,pick,mo):
    p=[np.empty_like(x) for x in plans[0]]
    for j,c in enumerate(pick):
        sl=slice(mo[j],mo[j+1])
        for z,y in zip(p,plans[c]):z[sl]=y[sl]
    for z in p:z[mo[len(pick)]:]=0
    return tuple(p)
def exp(m,v,f):
    op,lo,pc,obs,_,med,div=conto.griglia(m,m=='TR')
    k=f['day'].astype(int);j=f['id'].astype(int)
    cash=10000-np.bincount(k,weights=f['qty']*f['price']+f['fee'],minlength=len(v)-1).cumsum()
    if div is not None:
        u,rev=np.unique(j,return_inverse=True)
        pos=np.zeros((len(v)-1,len(u)));np.add.at(pos,(k,rev),f['qty'])
        cash+=np.cumsum((pos.cumsum(0)*div[1:len(v),u]).sum(1))
    ratio=(1-cash/v[1:])*100
    assert ratio.min()>-1.e-6 and ratio.max()<100.00001
    return ratio.mean(),(ratio<.00001).sum()
def task(pair):
    g,m=pair;st=time.time()
    with np.load(Q/f'seg_{g}_{m}.npz') as ar:z=dict(ar)
    with np.load(root/f'W31/privato/distanze/{g}_I.npz') as dist:conto.carica(m)['dist']=dist[m]
    mo=z['mo'];end=mo[-1];days=pd.DatetimeIndex(z['days']);idx=mo.searchsorted(np.arange(end),'right')-1
    assert len(mo)==83 and len(days)==end+1
    base=[tuple(z[k][h] for k in ('ids','w','mode','br','cap','shock')) for h in range(7)]
    records=[];bank={};data=[];lim=[0];err=0;nt=0;npref=0
    def run(pl,sc='cap_rit',en=end):
        nonlocal err,nt
        sig=hashlib.sha256()
        for x in pl:sig.update(x.tobytes())
        uid=(sc,sig.digest(),en)
        if uid not in bank:
            v,f,b,e=mot.run(m,pl,0,en,sc,np.zeros(en+1,bool))
            assert z['keep'][f['id']].all() and (v>0).all() and e<1.e-7
            assert np.all(pl[1]>=0) and np.all(pl[1].sum(1)<=1+1.e-10)
            nt+=1;err=max(err,e)
            bank[uid]=v,f,b
        return bank[uid]
    def record(label,pl,sc='cap_rit',detail=False):
        v,f,b=run(pl,sc)
        records.append([label,sc,len(f),int(f['stop'].sum()),f['fee'].sum(),*exp(m,v,f),*b])
        if detail:data.append(f);lim.append(lim[-1]+len(f))
        return v
    v=np.empty((7,3,16,end+1));plans=[None]*336
    for h in range(7):
        for j in range(2):
            for c in range(16):
                pl=settings(base[h],c,slice(None) if j==1 else slice(0))
                plans[48*h+16*j+c]=pl
                v[h,j,c]=run(pl)[0]
    with np.load(root/f'W31/privato/test_{g}_{m}.npz') as ref:
        for j,sc in enumerate(mot.scenari):
            vv,ff,_=run(plans[0],sc)
            np.testing.assert_equal(vv,ref['intero'][0,j]);np.testing.assert_equal(ff,ref['BP_'+sc])
    pre=gate(v,mo);cut=mo[48]
    np.testing.assert_equal(gate(v[...,:cut+1],mo[:49]),pre[...,:48])
    def complete(table,V,fore):
        for h,c in itertools.product(range(7),range(16)):
            off=np.flatnonzero(fore[h,c,idx]<=0)
            pl=settings(base[h],c,off)
            table[48*h+32+c]=pl;V[h,2,c]=run(pl)[0]
    complete(plans,v,pre)
    sc=scores(v.reshape(-1,end+1),mo,days)
    short=scores(v.reshape(-1,end+1)[:,:cut+1],mo[:49],days[:cut+1])
    np.testing.assert_equal(short,sc[:,:48])
    decisions=specs(sc)
    op=[];trials=[];stressnames=[];keys=list(decisions)
    for label,pick in decisions.items():
        pl=construct(plans,pick,mo)
        val=record(label,pl,detail=True);op.append(val)
        if label.endswith('_F'):np.testing.assert_equal(val,v.reshape(-1,end+1)[pick[0]])
        if label.endswith('_R') or label.endswith('_F'):
            for test in ('vol10','vol1'):
                trials.append(record(label,pl,test));stressnames.append(label+'@'+test)
        if label.endswith('_R'):
            va,fa,_=run(construct(plans,pick[:48],mo),'cap_rit',cut)
            np.testing.assert_equal(va,val[:cut+1])
            np.testing.assert_equal(fa,data[-1][data[-1]['day']<cut]);npref+=1
    # Cambio solo della finestra di stima, esclusione dei sei mesi centrali.
    plan2=plans.copy();u=v.copy();pre2=gate(u,mo,True);complete(plan2,u,pre2)
    pick2=specs(scores(u.reshape(-1,end+1),mo,days,1),True)
    pert=[run(construct(plan2,pick,mo))[0] for pick in pick2.values()]
    np.savez_compressed(Q/f'run_{g}_{m}.npz',days=days.values,mo=mo,grid=v.reshape(-1,end+1),operativi=op,nomi_operativi=keys,
        pick=list(decisions.values()),pred=pre,stress=trials,stressnames=stressnames,pred2=pre2,pick2=list(pick2.values()),
        pert=pert,pert_names=list(pick2),orders=np.concatenate(data),lim=lim,audit=[nt,err,npref])
    pd.DataFrame(records,columns='metodo scenario ordini stop costi esposto liquido acquisti_limitati vendite_limitate stop_limitati bloccati sedute_coda residui max_titoli'.split()).to_csv(Q/f'attr_{g}_{m}.csv',index=False,float_format='%.12g')
    print(g,m,nt,npref,err,round(time.time()-st,1),flush=True)
if __name__=='__main__':
    mot.s.setup_market()
    pairs=[(g,m) for g in (sys.argv[1:] or groups) for m in M]
    with mp.get_context('fork').Pool(int(os.getenv('JOBS',4))) as pool:pool.map(task,pairs,chunksize=1)
