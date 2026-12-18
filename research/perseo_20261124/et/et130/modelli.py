"""ET130. Sequential quarterly selection on matured forecast archives. Run from et/."""
import sys, argparse, itertools, hashlib
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import rankdata
sys.path.insert(0,'et126')
from build import data, many, rd, ID, M, key, annual_key
O = Path('et130/out')
L = Path('et130/lock')
T = '2024-01'
def save(rows,path):
    b = pd.DataFrame(rows).to_csv(index=False,float_format='%.15g').encode()
    if args.lock or path.parent==O: path.write_bytes(b)
    else: assert path.read_bytes()==b, path

def swaps():
    k=key+['old','challenger']
    a=rd('et118/out/scores.csv')
    b=rd('et111/out/events.csv')
    a=a.merge(b[k+['end','spread','status']],on=k,validate='1:1')
    for role,fn in [('old','held.csv'),('challenger','alternatives.csv.gz')]:
        u=rd('et99/out/'+fn)
        for t in ['last_price','latest_train','latest_plan']:
            assert ((u[t]<u.date)|u[t].isna()).all()
        a=a.merge(u[ID+['cal_mean','freq_mean']].rename(columns={'ticker':role}),
                  how='left',on=key+[role],validate='1:1',suffixes=('_a','_b'))
    assert len(a)==154 and (a.latest<a.date).all() and not a.duplicated(key).any()
    assert a.spread.notna().equals(a.status.eq("ok"))
    return a.set_index(key)

def inputs():
    a=many('et119/out/forecast_*.gz')
    b=np.concatenate([np.load(x,allow_pickle=False) for x in sorted(Path('et122/out').glob('pred*.npy'))])
    assert len(a)==120814 and a.ok.sum()==len(b)
    a.loc[a.ok,['lv','N']]=b[:,[0,3]]
    a['A']=a.p+a.down
    a['O']=a.sign
    u=a[a.ok]
    assert np.isfinite(u[['A','O','N','lv']]).all().all()
    np.testing.assert_allclose(u.A*u.O,u.p,atol=1.e-12)
    out=many('et119/out/outcome_*.gz')
    a=a.merge(out,on=ID,validate='1:1',how='left')
    assert a.complete.notna().all()
    return a

def label(g,d):
    assert g.complete.all() and g.end.nunique()==1
    i,j=pd.DatetimeIndex(d['dates']).get_indexer([g.date.iloc[0],g.end.iloc[0]])
    t=pd.Index(d['names']).get_indexer(g.ticker)
    assert j>i>=0 and t.min()>=0
    op=d['open'][[i,j]][:,t]; volume=d['volume'][[i,j]][:,t]
    good=((op>0)&(volume>0)&np.isfinite(op)&np.isfinite(volume)).all(axis=0)
    assert np.array_equal(good,g.valid)
    r=np.full(len(g),np.nan)
    r[good]=op[1,good]/op[0,good]-1
    y=r-np.nanmedian(r[g.rep.to_numpy()])
    assert np.array_equal(y>=.05,g.up) and np.array_equal(y<=-.05,g.dn)
    return y

def auc(y,v):
    c=y.sum()
    return (rankdata(v)[y].sum()-c*(c+1)/2)/(c*(len(y)-c)) if 0<c<len(y) else np.nan

def pair_acc(g,s):
    i,j=np.where(g.up.to_numpy()[:,None]&g.dn.to_numpy()[None,:])
    a,v,f=[g[k].to_numpy() for k in ['A','lv','family_id']]
    u=(abs(v[i]-v[j])<=np.log1p(.05))&(abs(a[i]-a[j])<=.01)&(f[i]!=f[j])
    return int(u.sum()),[(.5+.5*np.sign(x[i[u]]-x[j[u]])).mean() if u.any() else np.nan for x in s]

def preds(g,p,adj,proposal):
    A,N,V,B=[g[k].to_numpy() for k in ['A','N','lv','O']]
    bins=np.minimum(9,(10*A).astype(int))
    z={}
    z['L03']={str(w):np.clip(A+w*adj[bins],0,1) for w in [0,.5,1]}
    neut=np.full(len(g),.5)
    z['L04']={'N':N,'O':B,'neutral':neut,'NO':(N+B)/2,'N0':(N+neut)/2,'O0':(B+neut)/2,'NO0':(N+B+neut)/3}
    sd=np.exp(V)*np.sqrt(21)
    for i,base in enumerate([.05,-.05,0.]):
        val=p['scale'+str(i)]*sd+base
        if i==2:val=np.clip(val,-.05,.05)
        fixed=np.full(len(g),p['mu'+str(i)])
        z['L05'+str(i)]={'scale':val,'fixed':fixed,'mix':(val+fixed)/2}
    sc=np.vstack([p.lo1*sd,p.hi1*sd])
    flat=np.tile([[p.lo0],[p.hi0]],(1,len(g)))
    z['L06']={'scale':sc,'fixed':flat,'mix':(sc+flat)/2,'90':sc*.9,'110':sc*1.1}
    r=g.rep.to_numpy()
    pos=g.position.to_numpy()[r]
    ranks={k:rankdata(x) for k,x in [('ET90',g.p.to_numpy()[r]),('vol',V[r]),('AN',(A*N)[r]),('ORIG',-pos)]}
    for l,h in itertools.combinations(list(ranks),2):ranks[l+'+'+h]=(ranks[l]+ranks[h])/2
    z['L07']=ranks
    z['L08']={k:np.lexsort((pos,-x))[:10] for k,x in ranks.items()}
    if proposal is not None:
        v=proposal
        a={'ET99':v.cal_mean_b-v.cal_mean_a,'zero':0.,'ET105':v.ET105,'ET108':v.ET108,'ET111':v.ET111,'role':v.freq_mean_b-v.freq_mean_a}
        if np.isfinite(list(a.values())).all():
            a.update({k+'/2':x/2 for k,x in a.items() if k!='zero'})
            z['L09']=a
    return z

def losses(g,y,z,v):
    # This function is called in training only once the entire label has matured.
    ok=np.isfinite(y)
    up=y>=.05;dn=y<=-.05;ext=up|dn; r=g.rep.to_numpy()
    def squared(c,target,idx,scale=1.):
        if idx.any():
            a[c]={k:np.square((x[idx]-target[idx])*scale).mean() for k,x in z[c].items()}
    a={}
    if ok.any():
        squared('L03',ext,ok)
        squared('L04',up,ext)
        for i,b in enumerate([up,dn,ok&~ext]):squared('L05'+str(i),y,b,100)
        def interval(b):
            lo,hi=b[:,ok]
            return 100*np.mean(hi-lo+10*(np.maximum(0,lo-y[ok])+np.maximum(0,y[ok]-hi)))
        a['L06']={k:interval(x) for k,x in z['L06'].items()}
        y1=up[r][ok[r]]
        if 0<y1.sum()<len(y1):
            a['L07']={k:-auc(y1,x[ok[r]]) for k,x in z['L07'].items()}
        if all(len(i)==10 and ok[r][i].all() for i in z['L08'].values()):
            a['L08']={k:-100*up[r][i].mean() for k,i in z['L08'].items()}
    if 'L09' in z and np.isfinite(v.spread):
        a['L09']={k:(100*(x-v.spread))**2 for k,x in z['L09'].items()}
    return a

def choice(obj,tape):
    t=[r for r in tape if obj in r[1]]
    if not t:return None,0,''
    names=list(t[0][1][obj])
    mat=np.array([[r[1][obj][k] for k in names] for r in t])
    assert np.isfinite(mat).all()
    x=mat.mean(0)
    return names[int(np.where(x<=x.min()+1e-14)[0][0])] if len(t)>=12 else names[0],len(t),max(r[0] for r in t)

def lock():
    a=inputs();s=swaps()
    co=rd('et122/out/parameters.csv').set_index(['market','cut'])
    rows=[]; choices=[]; calibrations=[]; pending=[]
    for m in M:
        d=data(m); remain=[]; history=[]; errors=[]; counts=[]
        u=a[a.market==m].copy()
        for q,tr in u.groupby(u.date.map(annual_key)):
            p=co.loc[m,q]
            assert p['last']<q
            later=[]
            for old in remain:
                dt,t,g,z,v=old
                maturity=t.end.iloc[0]
                if t.complete.all() and maturity<q:
                    assert dt<maturity
                    y=label(t,d)[t.ok]
                    l=losses(g,y,z,None)
                    history.append((maturity,l))
                    vals=g.A.to_numpy()
                    valid=np.isfinite(y)
                    bins=np.minimum(9,(vals[valid]*10).astype(int))
                    c=np.bincount(bins,minlength=10)
                    diff=np.bincount(bins,weights=(np.abs(y[valid])>=.05)-vals[valid],minlength=10)
                    errors.append(diff/np.maximum(c,1))
                    counts.append(c>0)
                else:later.append(old)
            remain=later
            adj=np.sum(errors,axis=0)/(6+np.sum(counts,axis=0)) if counts else np.zeros(10)
            calibrations.append([m,q,*adj])
            for dt,t in tr.groupby('date'):
                g=t[t.ok].copy()
                v=s.loc[m,dt] if (m,dt) in s.index else None
                z=preds(g,p,adj,v)
                last=max((u[0] for u in history),default='')
                assert last<q<=dt
                take={}
                for obj,models in z.items():
                    winner,n,end=choice(obj,history)
                    winner=winner or next(iter(models))
                    assert winner in models and end<q
                    take[obj]=winner
                    choices.append(dict(market=m,date=dt,cut=q,layer=obj,selected=winner,train=n,last=end))
                h=hashlib.sha256()
                h.update(g.ticker.to_csv(index=False).encode())
                for obj,models in z.items():
                    for name,vv in models.items():
                        h.update((obj+'|'+name+'|').encode())
                        h.update(np.asarray(vv,dtype='<f8').round(11).tobytes())
                rows.append(dict(market=m,date=dt,n=len(g),sha256=h.hexdigest()))
                remain.append((dt,t,g,{k:v1 for k,v1 in z.items() if k!='L09'},None))
                pending.append((m,dt,t,g,z,v,p,take))
            # Add proposals independently for the NEXT quarter. Availability is tested against that cut.
            nq=str((pd.Period(q,freq='Q')+1).start_time.date())
            for mm,dt,t,g,z,v,sel,params in pending:
                if mm!=m or 'L09' not in z or not isinstance(v.end,str) or not (q<=v.end<nq) or not np.isfinite(v.spread):continue
                assert dt<v.end
                history.append((v.end,dict(L09={k:(100*(x-v.spread))**2 for k,x in z['L09'].items()})))
    save(rows,L/'previsioni.csv')
    save(choices,L/'scelte.csv')
    save(pd.DataFrame(calibrations,columns=['market','cut']+['d'+str(i) for i in range(10)]),L/'residui.csv')
    assert len(rows)==174
    return pending

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    op=parser.add_mutually_exclusive_group(required=True)
    op.add_argument('--lock',action='store_true')
    op.add_argument('--score',action='store_true')
    args=parser.parse_args()
    tape=lock()
    if args.score:
        from misura import evaluate
        evaluate(tape)
