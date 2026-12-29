"""F13. Conti interni e conti esterni continui. Argomenti F06 F07 F08 F11 F12 F13 uscita area."""
import numpy as np,pandas as pd,sys,time
from pathlib import Path
from contextlib import ExitStack
from motore import prepara
from segnali import flags
from criteri import G,S,tempo,utilita,mature,eta
assert __debug__
P,L,F,B,A,W,U=map(Path,sys.argv[1:8])
m=sys.argv[8]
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
def diverso(plan,ref):
    idx,w,q=plan;x,y,z=ref
    return ((idx!=x)&((w>0)|(y>0))).any(1)|(w!=y).any(1)|(q!=z).any(1)
new=list('JKXYZ')
def attiva(tag,first,partenza):
    v=partenza.copy()
    ok=(v.sum(1)==1)&(v[:,1]<.75)&tag[month]&((first[month]<0)|(np.arange(n)<first[month]))
    v[ok]+=np.array([-.25,.25])
    return (ids,w,v)
aud=[];stima={};diffs=[]
with ExitStack() as stack:
    def get(f,k):return stack.enter_context(np.load(f/f'{m}_{k}.npz'))
    pf=get(A,'piani')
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
        flags0,yes=flags(mf,wf,mo)
        h=wf['h'];yes&=yh[h-1]>yh[h-6]
        ok21=(yh[h-1]>yh[h-22])&(wf['x'][:,10]==1)
        def primo(mask):
            first=np.full(82,-1)
            for i in h[mask]:
                t=month[i]
                if first[t]<0:first[t]=i
            return first
        fast=primo(yes);slow=primo(yes&ok21)
        x=leggi(pf,'F')[2]
        plans=dict(J=attiva(flags0['C'],slow,q),K=attiva(flags0['R'],slow,q),X=(ids,w,x),
                   Y=attiva(flags0['C'],fast,x),Z=attiva(flags0['C'],slow,x))
        for t,b in enumerate(mo[:-1]):
            aud.append(dict(area=m,gruppo=g,t=t,giorno=str(days[b])[:10],C=int(flags0['C'][t]),R=int(flags0['R'][t]),h1=fast[t],h21=slow[t]))
        for a,b in [(k,'T') for k in new]+[('Y','X'),('Z','X'),('Z','Y')]:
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
for name,archive in [('piani',piani),('nav',dict(days=days,**nav)),('ordini',orders)]:
    np.savez_compressed(U/f'{m}_{name}.npz',**archive)
info('OK')
