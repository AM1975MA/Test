"""F11. Argomenti radice F06, F07, F08, F09, F10, F11, dati, uscita, mercato."""
import numpy as np,pandas as pd,sys,time
from pathlib import Path
from contextlib import ExitStack
from motore import prepara
from criteri import G,S,tempo,utilita,mature,eta
assert __debug__
P,L,F,A,B,R,T,U=map(Path,sys.argv[1:9])
m=sys.argv[9]
assert m in ['TR','USA','EU']
normale=U
sens=len(sys.argv)>10
if sens:
    assert m=='USA'
    U=Path(sys.argv[10])
    G=['09B','14A']
U.mkdir(parents=True,exist_ok=True)
with np.load(P/f'run/{m}_piani.npz') as z:d=dict(z)
with np.load(F/f'{m}_mercato.npz') as z:e=dict(z)
days,mo,ix=e['days'],e['mo'],d['ix']
n=len(days);nc=e['op'].shape[1]
assert np.array_equal(mo,np.flatnonzero(~pd.DatetimeIndex(days).to_period('M').duplicated()))
assert len(mo)==83 and mo[-1]==n-1
arrays=tuple(e[k] for k in ('op','lo','pc','ok','conf','med'))+(e['div'] if m=='TR' else None,)
sim=prepara(e,arrays,e['vol'])
nav={};orders={};stats=[];scelte=[];controlli=[];piani={}
start=time.time()
def info(*x):print(m,int(time.time()-start),*x,flush=True)
def write(tag,ar):pd.DataFrame(ar).to_csv(U/f'{m}_{tag}.csv',index=False,float_format='%.13g')
def key(g,s,name,b=0):return '_'.join(['lungo' if b==0 else 'breve',g,s,name])
def metric(y,t):
    length=(t[-1]-t[0])/np.timedelta64(1,'D')/365.2425
    cagr=100*((y[-1]/y[0])**(1/length)-1)
    dd=100*(y/np.maximum.accumulate(y)-1).min();r=y[1:]/y[:-1]-1
    return dict(finale=y[-1],totale=100*(y[-1]/y[0]-1),CAGR=cagr,MaxDD=dd,Calmar=cagr/(-dd),
                Sortino=r.mean()*np.sqrt(252)/np.sqrt((np.minimum(0,r)**2).mean()))
def run(g,s,name,plan,b=0):
    ids,w,q=plan
    kk=key(g,s,name,b)
    lag,volume,bp,slip=S[s]
    args=(m,ids,w,mode,dist,cp,mo[b])
    cfg=dict(lag=lag,bp=bp,slip=slip,intere=1,volume=volume,shock=shock,variante='E',vincolo='J',quote=q,bm=bm)
    y,o,logs,c=sim(*args,mo[-1],**cfg)
    assert c['anticipati']==c['attese_dati']==c['nuovi_gap']==0 and logs[-1]<1e-6
    assert y[0]==10000 and y.min()>0 and (o['day']<mo[-1]).all()
    if g=='FULL' and s=='c1' and not b:
        for t in (36,48,72):
            cut=mo[t]
            y0,o0,*_=sim(*args,cut,**cfg)
            np.testing.assert_array_equal(y0,y[:cut+1])
            np.testing.assert_array_equal(o0,o[o['day']<cut])
            controlli.append(dict(area=m,regola=name,termine=str(days[cut])[:10],saldi=len(y0),ordini=len(o0),errori=0))
    nav[kk]=y;orders[kk]=o
    rec=dict(area=m,chiave=kk,gruppo=g,periodo='lungo' if not b else 'breve',scenario=s,regola=name,**metric(y,days[mo[b]:]),
             ordini=len(o),costi=o['fee'].sum(),stop=int(o['stop'].sum()),oltre_due=c['extra_due'],aperti=logs[5])
    for u,v,lab in [(0,36,'inizio'),(36,48,'nel2023'),(0,48,'fino2023'),(48,82,'dal2024'),(0,72,'fino2025'),(72,82,'nel2026')]:
        u=max(u,b)
        if u>=v:continue
        z=y[mo[u]-mo[b]:mo[v]-mo[b]+1];r=metric(z,days[mo[u]:mo[v]+1])
        rec[lab]=r['totale'] if lab in ('nel2023','nel2026') else r['CAGR']
        rec['DD_'+lab]=r['MaxDD']
    stats.append(rec)
    return y
bm=int(e['bm'])
month=np.minimum(81,np.searchsorted(mo,np.arange(n),side='right')-1)
def rientro(quota,signal,immediato=False):
    q=quota.copy();delta=np.zeros(n)
    for a,b in zip(mo,mo[1:]):
        if q[a,1]==0:continue
        assert np.all(q[a:b]==q[a]) and q[a].sum()==1
        spent=np.minimum(q[a,1],(1 if immediato else .25)*np.cumsum(signal[a:b]))
        delta[a:b]=spent
    q[:,0]+=delta;q[:,1]-=delta
    return q
def assembla(plans,who):
    return tuple(np.stack(v,axis=1)[np.arange(n),who[month]] for v in zip(*plans))
def diverso(plan,ref):
    idx,w,q=plan;x,y,z=ref
    return ((idx!=x)&((w>0)|(y>0))).any(1)|(w!=y).any(1)|(q!=z).any(1)
mods=[k+s for s in ('','_12','_reg') for k in 'RABVDX']+['Y','M','M0']
def vota(y,H,times):
    u=np.array([utilita(v,H,times) for v in y]).T
    r=np.array([np.diff(np.log(v[times])) for v in y]).T
    res=[];log=[];ww=[]
    for t,b in enumerate(times[:-1]):
        k=mature(t,times,b)
        w=np.zeros(82)
        if len(k):
            assert times[k[-1]+1]<=b-5
            w[k]=tempo(k)
        def scelta(x):
            if len(k)<12:return 0
            return np.flatnonzero(x>=x.max()-1.e-12)[0]
        a=w[k]@u[k];b0=w[k]@r[k]
        res.append((scelta(a),scelta(b0)));log.append(np.r_[len(k),times[k[-1]+1] if len(k) else -1,a,b0]);ww.append(w)
    return np.array(res),np.array(log),np.array(ww)
from indicatori import performance
with np.load(T/f'Perseo_F29/frozen/corrette/{m}.npz') as raw:
    k=pd.DatetimeIndex(raw['dates']).get_indexer(days);assert np.all(np.diff(k)==1)
    log=np.log(raw['close'][k])
stima={};aud=[];diffs=[]
with ExitStack() as stack:
    def get(f,k):return stack.enter_context(np.load(f/f'{m}_{k}.npz'))
    zold=get(A,'piani');prevL=get(L,'nav');prevZ=get(A,'nav');pr=get(B,'piani');prevJ=get(B,'nav')
    for f in (prevL,prevZ,prevJ):np.testing.assert_array_equal(f['days'],days)
    old=get(R,'piani');n0=get(R,'nav')
    for g in G:
        short,basew,mode,br,cp,shock=(d[g+'_'+k] for k in ['ids','w','mode','br','cap','shock'])
        baseids=np.r_[ix,nc,nc+1][short].astype(int)
        with np.load(P/f'work/W31/privato/distanze/{g}_I.npz') as z:base=z[m]
        dist=base if br.all() else np.where(br[:,None],base,.055)
        def leggi(ar,k):return tuple(ar[g+'_'+k+'_'+v] for v in ('ids','w','q'))
        J=leggi(pr,'J');gg=leggi(pr,'G');Z=leggi(zold,'Z')
        ids,w,q=J
        np.testing.assert_array_equal(w,basew)
        yh=prevL[key(g,'c1','H')];yi=prevL[key(g,'c1','I')]
        stored={'J':prevJ[key(g,'c1','J')],'G':prevJ[key(g,'c1','G')],'Z':prevZ[key(g,'c1','Z')]}
        mats=[];told=[];valid=[];choices=[];primo=ids.copy()
        with np.load(F/f'{m}_{g}_fit.npz') as fix:
            x={k:fix[k] for k in ('t','h','ids','ends','coppie','score')}
        ht=x['h'];offset=0
        for r,(a,b) in enumerate(zip(ht,np.r_[ht[1:],n])):
            while offset<r and ht[offset]+26<=a:
                j=offset;offset+=1
                past=slice(*x['ends'][j:j+2]);h=ht[j];assert h+21<=a-5
                ix0=x['ids'][past]
                pe=performance(log[h+21,ix0]-log[h,ix0],x['score'][past][:,[0,1,3]])[:,:2]
                if np.isfinite(pe).all():mats.append(pe);valid.append(h+21)
            vals=np.mean(mats[-12:],axis=0) if mats else np.zeros((3,2));score=vals.mean(1)
            u=int(np.flatnonzero(score>=score.max()-1.e-12)[0]) if len(valid)>=6 else 0
            j=[0,1,3][u];ok=len(valid)>=6 and vals[u].min()>(1.e-12 if sens else 0)
            if ok:
                t=np.arange(a,b)
                first=x['coppie'][r,j,0];sl=slice(*x['ends'][r:r+2])
                v=np.full(nc+2,np.nan);v[x['ids'][sl]]=x['score'][sl,j]
                pick=(w[t].min(1)>0)&(w[t,1]<=w[t,0])&(ids[t]!=first).all(1)&(v[first]>v[ids[t,1]])
                primo[t[pick],1]=first
            choices.append([x['t'][r],a,len(valid),valid[-1] if valid else -1,u,int(ok),*vals[u]])
        stima[g+'_ranking']=np.array(choices)
        plans={k:leggi(old,k) for k in ('T','S0','E','P0','O')}
        plans['P1']=(primo,w,q);plans['E1']=(primo,w,plans['E'][2])
        for k in ('P1','E1'):stored[k]=run(g,'c1',k,plans[k])
        for k in ('S0','T'):stored[k]=n0[key(g,'c1',k)]
        noms=['J','Z','G','P1','S0','T','E1']
        allp=dict(plans,J=J,Z=Z,G=gg);y=[stored[k] for k in noms]
        win,values,weights=vota(y,yh,mo)
        for t in (36,48,72):
            cut=mo[t];test=vota([v[:cut+1] for v in y],yh[:cut+1],mo[:t+1])
            for a,b in zip(test,(win,values,weights)):np.testing.assert_array_equal(a,b[:t])
        plans['O1']=assembla([allp[k] for k in noms],win[:,0])
        stima[g+'_win']=win;stima[g+'_voti']=values
        for t,h in enumerate(mo[:-1]):
            aud.append(dict(area=m,gruppo=g,t=t,giorno=str(days[h])[:10],O1=noms[win[t,0]],ultimo=int(values[t,1])))
        for name,ctrl in [('P1','P0'),('E1','E'),('O1','O')]:
            ch=diverso(plans[name],plans[ctrl])[:-1]
            diffs.append(dict(area=m,gruppo=g,prova=name,base=ctrl,mesi=len(set(month[:-1][ch])),giorni=ch.sum()))
            for tag,val in zip(('ids','w','q'),plans[name]):piani[g+'_'+name+'_'+tag]=val
            for sc in S:
                if not (sc=='c1' and name in stored):run(g,sc,name,plans[name])
                if g=='FULL':run(g,sc,name,plans[name],48)
        if g=='FULL' or g.endswith('B'):info(g,len(stats))
assert len(stats)==len(nav)==len(orders)==(24 if sens else 384)
write('esiti',stats);write('decisioni',aud);write('tagli',controlli);write('differenze',diffs)
for name,archive in [('pesi',stima),('piani',piani),('nav',dict(days=days,**nav)),('ordini',orders)]:
    np.savez_compressed(U/f'{m}_{name}.npz',**archive)
info('OK')
