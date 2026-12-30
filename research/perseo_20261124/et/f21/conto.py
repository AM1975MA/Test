"""F21. Conti interni e conti esterni continui. Argomenti F06 F07 F08 F13r uscita area."""
import numpy as np,pandas as pd,sys,time
from pathlib import Path
from contextlib import ExitStack
from motore import prepara
from segnali import variabili
from modelli import misure,regimi,seleziona,NUOVE
from criteri import G,S,tempo,utilita,mature,eta
assert __debug__
P,L,F,B,U=map(Path,sys.argv[1:6])
m=sys.argv[6]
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
parziali={};stop={};scelte={}
banda,incerto,accel=misure(e)
def run(g,s,name,plan,b=0):
    diario=[];eventi=([],[])
    pesi,stile,cap21=plan
    kk=key(g,s,name,b)
    lag,volume,bp,slip=S[s]
    args=(m,ids,pesi,mode,dist,cp,mo[b])
    cfg=dict(lag=lag,bp=bp,slip=slip,intere=1,volume=volume,shock=shock,variante='E',vincolo='J',quote=q,bm=bm,flags=flags,calc=calc,fit=fit,month=month,diario=diario,rischio=(stile,banda,incerto,accel),registro21=eventi)
    y,o,logs,c=sim(*args,mo[-1],**cfg)
    assert c['anticipati']==c['attese_dati']==c['nuovi_gap']==0 and logs[-1]<1e-6
    assert y[0]==10000 and y.min()>0 and (o['day']<mo[-1]).all()
    parziali[kk]=np.array(eventi[0],float).reshape(-1,8)
    stop[kk]=np.array(eventi[1],float).reshape(-1,9)
    assert sum(z[3] for z in diario)==c['accorpate']
    if g=='FULL' and s=='c1' and not b:
        cfg.update(registro21=None,diario=None)
        for t in (24,36,47,48,60,72):
            cut=mo[t]
            y0,o0,*_=sim(*args,cut,**cfg)
            np.testing.assert_array_equal(y0,y[:cut+1])
            np.testing.assert_array_equal(o0,o[o['day']<cut])
            controlli.append(dict(area=m,regola=name,termine=str(days[cut])[:10],saldi=len(y0),ordini=len(o0),errori=0))
    nav[kk]=y;orders[kk]=o
    rec=dict(area=m,chiave=kk,gruppo=g,periodo='lungo' if not b else 'breve',scenario=s,regola=name,**metric(y,days[mo[b]:]),
             ordini=len(o),costi=o['fee'].sum(),stop=int(o['stop'].sum()),oltre_due=c['extra_due'],aperti=logs[5],**{j:c[j] for j in ('proposte','ammissibili','rinviate','dimezzate','protette','fasce','accorpate','incroci')})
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
piani={};audit=[]
with ExitStack() as stack:
    def get(f,k):return stack.enter_context(np.load(f/f'{m}_{k}.npz'))
    prevL=get(L,'nav');pr=get(B,'piani');prevT=get(B,'nav');po=get(B,'ordini')
    gnav=get(Path('sim17r'),'nav');god=get(Path('sim17r'),'ordini')
    for f in (prevL,prevT,gnav):np.testing.assert_array_equal(f['days'],days)
    ref=pd.read_csv(f'sim20/{m}_esiti.csv').set_index('chiave',drop=False)
    for ng,g in enumerate(G):
        short,basew,mode,br,cp,shock=(d[g+'_'+k] for k in ['ids','w','mode','br','cap','shock'])
        with np.load(P/f'work/W31/privato/distanze/{g}_I.npz') as z:base=z[m]
        dist=base if br.all() else np.where(br[:,None],base,.055)
        ids,w,q=tuple(pr[g+'_Z_'+v] for v in ('ids','w','q'))
        np.testing.assert_array_equal(w,basew)
        yh=prevL[key(g,'c1','H')]
        calc=variabili(e,yh,prevT[key(g,'c1','Z')])
        with np.load(f'sim17r/{m}_{g}_fit.npz') as r:fit=dict(r)
        flags=np.full(n,6,np.int8)
        models={}
        for name,rNAV,rORD in [('Z',prevT,po),('g',gnav,god)]:
            for sc in S:
                for st in ([0,48] if g=='FULL' else [0]):
                    kk=key(g,sc,name,st);nav[kk]=rNAV[kk];orders[kk]=rORD[kk]
                    stats.append(ref.loc[kk].to_dict())
        risque,vif=regimi(ids,w,q,mo,bm,incerto,accel)
        for lag in '12':
            sc='c'+lag
            refg=nav[key(g,sc,'g')]
            plans={'g':(w,np.zeros(n,np.int8),np.ones(n))}
            for name in NUOVE:
                prefix=g+'_'+sc+'_'+name+'_'
                if name in 'CAP':
                    opts='SMF' if name=='C' else 'gSCTV'
                    vs=[nav[key(g,sc,l)] for l in opts]
                    sel=seleziona(mo,vs,refg,name=='A')
                    if g=='FULL':
                        for t in (24,36,47,48,60,72):
                            cut=mo[t]
                            sub=seleziona(mo[:t+1],[a[:cut+1] for a in vs],refg[:cut+1],name=='A')
                            for k in sub:np.testing.assert_array_equal(sub[k],sel[k][:t])
                    for k,v in sel.items():scelte[prefix+k]=v
                    ixsel=sel['pick'][month]
                if name in 'AP':
                    pl=tuple(np.stack([plans[l][i] for l in opts])[ixsel,np.arange(n)] for i in range(3))
                else:
                    if name in 'SMF':cap21=np.full(n,dict(S=1.,M=.65,F=.40)[name])
                    if name=='C':cap21=np.array([1.,.65,.4])[ixsel]
                    if name in 'TV':cap21=plans['C'][2]
                    style=np.full(n,dict(S=1,M=2,F=2,C=2,T=3,V=4)[name],np.int8)
                    pl=(np.where(vif if name=='V' else risque,w*cap21[:,None],w),style,cap21)
                plans[name]=pl
                for field,v in zip(('w','stile','cap'),pl):piani[prefix+field]=v
                for scenario in [sc,'s'+lag]:
                    run(g,scenario,name,pl)
                    if g=='FULL':run(g,scenario,name,pl,48)
        if g=='FULL' or g.endswith('B'):info(g,len(stats))
assert len(stats)==len(nav)==len(orders)==128*(len(NUOVE)+2)
write('esiti',stats);write('tagli',controlli)
for name,archive in [('scelte',scelte),('piani',piani),('parziali',parziali),('stop',stop),('nav',dict(days=days,**nav)),('ordini',orders)]:
    np.savez_compressed(U/f'{m}_{name}.npz',**archive)
info('OK')
