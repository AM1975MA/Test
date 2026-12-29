"""F13. Conti interni e conti esterni continui. Argomenti F06 F07 F08 F11 F13 uscita area."""
import numpy as np,pandas as pd,sys,time
from pathlib import Path
from contextlib import ExitStack
from motore import prepara
from segnali import flags
from criteri import G,S,tempo,utilita,mature,eta
assert __debug__
P,L,F,B,W,U=map(Path,sys.argv[1:7])
m=sys.argv[7]
assert m in ['TR','USA','EU']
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
def assembla(plans,who):
    return tuple(np.stack(v,axis=1)[np.arange(n),who[month]] for v in zip(*plans))
def diverso(plan,ref):
    idx,w,q=plan;x,y,z=ref
    return ((idx!=x)&((w>0)|(y>0))).any(1)|(w!=y).any(1)|(q!=z).any(1)
new='CS VS WS ES LS PS PM'.split()
votabili=list('TCVWEUL')
def vota(y,H,times):
    r=np.array([np.diff(np.log(v[times])) for v in y]).T
    neg=np.array([eta(v)[times[1:]]>=63 for v in y]).T
    hr=np.diff(np.log(H[times]));forte=H[times[1:]]/H[times[:-1]]>=1.1
    ordin=np.where(forte[:,None],0.,r+.5*np.minimum(0.,r)-.01*neg)
    util=ordin-2*forte[:,None]*np.maximum(0.,np.maximum(r[:,0],hr)[:,None]-r)
    res=[];log=[];ww=[]
    for t,b in enumerate(times[:-1]):
        k=mature(t,times,b)
        w0=np.zeros(82)
        if len(k):
            assert times[k[-1]+1]<=b-5
            w0[k]=tempo(k)
        f=k[forte[k]]
        ok=(r[f]-r[f,:1]).sum(0)>=np.log(.99)-1.e-12
        def scegli(u,guard=False):
            scores=w0[k]@u[k]
            vals=np.where(ok if guard else True,scores,-np.inf)
            ix=np.flatnonzero(vals>=vals.max()-1.e-12)[0] if len(k)>=12 and len(f)>=2 else 0
            return ix,scores
        p,a=scegli(util,True);g0,b0=scegli(r);n0,c0=scegli(ordin)
        res.append((p,g0,n0));log.append(np.r_[len(k),times[k[-1]+1] if len(k) else -1,len(f),a,b0,c0,ok]);ww.append(w0)
    return np.array(res),np.array(log),np.array(ww)
def crea(mf,wf,yh,T):
    ids,w,q=T;libero=q.sum(1)==1
    marks,yes=flags(mf,wf,mo)
    idx_m=np.searchsorted(mo,mf['h'])
    strict=np.zeros(len(mo)-1,bool);strict[idx_m]=mf['pred'][:,0]>mf['base'][:,0]+1.e-12
    for k in ['C','V','regime']:marks[k]&=strict
    h=wf['h'];yes&=yh[h-1]>yh[h-6]
    h1=np.full(82,-1);h2=h1.copy()
    for i in h[yes]:
        t=month[i]
        if h1[t]<0:h1[t]=i
        elif h2[t]<0:h2[t]=i
    def attivo(tag):return libero&marks[tag][month]
    giorni=np.arange(n)
    def da(x):return (x[month]>=0)&(giorni>=x[month])&libero
    primo=da(h1);secondo=da(h2)
    plans={}
    def piu(mask):
        z=q.copy();z[mask&(q[:,1]<.75)]+=np.array([-.25,.25])
        return (ids,w,z)
    for k in 'BACR':plans[k]=piu(attivo(k))
    idx=ids.copy()
    take=attivo('C')&(w[:,1]>0)&((ids[:,0]!=bm)|(w[:,0]==0))
    idx[take,1]=bm;plans['S']=(idx,w,q)
    z=w.copy();z[attivo('D'),1]=0.;plans['D']=(ids,z,q)
    resto=np.clip(np.floor(8*q[:,0]*(1.-w.sum(1))+1.e-10)/8.,0,.25)
    resto=np.where(attivo('V'),np.minimum(resto,.75-q[:,1]),0.)
    v=q+np.column_stack((-resto,resto));wv=w.copy()
    ad=resto>0;wv[ad]=w[ad]*(q[ad,:1]/v[ad,:1])
    assert wv.sum(1).max()<=1.+1.e-10
    np.testing.assert_allclose(wv*v[:,:1],w*q[:,:1],atol=1.e-13)
    plans['V']=(ids,wv,v)
    plans['W']=piu(attivo('C')&~primo)
    idx2=idx.copy();idx2[primo]=ids[primo]
    plans['E']=(idx2,w,q)
    z=q.copy();z[primo&(q[:,1]>0)]+=np.array([.25,-.25]);plans['U']=(ids,w,z)
    active=attivo('C')[mo[:-1]]&(q[mo[:-1],1]<.75)
    z2=plans['W'][2].copy()
    go=np.where(active[month],secondo,primo)
    z2[go]=z[go];plans['L']=(ids,w,z2)
    marks.update(h1=h1,h2=h2)
    return plans,marks
aud=[];stima={};diffs=[]
with ExitStack() as stack:
    def get(f,k):return stack.enter_context(np.load(f/f'{m}_{k}.npz'))
    base13=get(W,'nav');p13=get(W,'piani')
    prevL=get(L,'nav');pr=get(B,'piani');prevT=get(B,'nav')
    for f in (prevL,prevT):np.testing.assert_array_equal(f['days'],days)
    for g in G:
        short,basew,mode,br,cp,shock=(d[g+'_'+k] for k in ['ids','w','mode','br','cap','shock'])
        baseids=np.r_[ix,nc,nc+1][short].astype(int)
        with np.load(P/f'work/W31/privato/distanze/{g}_I.npz') as z:base=z[m]
        dist=base if br.all() else np.where(br[:,None],base,.055)
        def leggi(ar,k):return tuple(ar[g+'_'+k+'_'+v] for v in ('ids','w','q'))
        T=leggi(pr,'T');Q=leggi(pr,'Q')
        ids,w,q=T
        np.testing.assert_array_equal(w,basew)
        yh=prevL[key(g,'c1','H')];yi=prevL[key(g,'c1','I')]
        stored={k:prevT[key(g,'c1',k)] for k in ('T','Q')}
        with np.load(W/f'{m}_{g}_fit.npz') as db:
            mf,wf=[{k[2:]:db[k] for k in db.files if k.startswith(prefix)} for prefix in ('m_','w_')]
        candid,fields=crea(mf,wf,yh,T)
        plans={k+'S':candid[k] for k in 'CVWEL'}
        for k in list(plans):stored[k]=run(g,'c1',k,plans[k])
        for name in ['PS','PM']:
            pool=[k+'S' if k not in ('T','U') and name=='PS' else k for k in votabili]
            y=[stored[k] if k in stored else base13[key(g,'c1',k)] for k in pool]
            res,record,wt=vota(y,yh,mo)
            for t in (36,48,72):
                cut=mo[t];test=vota([v[:cut+1] for v in y],yh[:cut+1],mo[:t+1])
                for a,b in zip(test,(res,record,wt)):np.testing.assert_array_equal(a,b[:t])
            for label,val in zip(('scelte','voti','pesi'),(res,record,wt)):stima[g+'_'+name+'_'+label]=val
            plans[name]=assembla([T if k=='T' else plans[k] if k in plans else leggi(p13,k) for k in pool],res[:,0])
            fields[name]=np.array(pool)[res[:,0]]
        for t,b in enumerate(mo[:-1]):
            aud.append(dict(area=m,gruppo=g,t=t,giorno=str(days[b])[:10],n=int(record[t,0]),ultimo=int(record[t,1]),
                 forti=int(record[t,2]),**{k:int(v[t]) if k not in ('PS','PM') else v[t] for k,v in fields.items() if k in ['C','V','h1','h2','PS','PM','regime']}))
        for a,b in [(k,'T') for k in new]+[('PS','PM')]:
            changes=diverso(plans[a],T if b=='T' else plans[b])[:-1];jj=np.flatnonzero(changes)
            diffs.append(dict(area=m,gruppo=g,prova=a,base=b,giorni=len(jj),mesi=len(set(month[jj])),mesi_pre=len(set(month[jj][month[jj]<47])),primo=str(days[jj[0]])[:10] if len(jj) else ''))
        assert set(plans)==set(new)
        for name in new:
            pl=plans[name]
            assert np.array_equal(pl[0][:,0],ids[:,0])
            assert (pl[1].sum(1)<=1.+1e-10).all()
            assert (pl[2]>=0).all() and (pl[2].sum(1)<=1).all()
            for tag,val in zip(('ids','w','q'),pl):piani[g+'_'+name+'_'+tag]=val
            for sc in S:
                if not (sc=='c1' and name in stored):run(g,sc,name,pl)
                if g=='FULL':run(g,sc,name,pl,48)
        if g=='FULL' or g.endswith('B'):info(g,len(stats))
assert len(stats)==len(nav)==len(orders)==128*len(new)
write('esiti',stats);write('decisioni',aud);write('tagli',controlli);write('differenze',diffs)
for name,archive in [('pesi',stima),('piani',piani),('nav',dict(days=days,**nav)),('ordini',orders)]:
    np.savez_compressed(U/f'{m}_{name}.npz',**archive)
info('OK')
