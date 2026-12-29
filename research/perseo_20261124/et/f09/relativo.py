"""F09B. Argomenti radice F06, F07, F08, F09, uscita, mercato."""
import numpy as np,pandas as pd,sys,time
from pathlib import Path
from motore import prepara
from criteri import G,S,tempo,utilita,mature,eta
assert __debug__
P,L,F,A,U=map(Path,sys.argv[1:6])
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
voti=pd.read_csv(L/f'{m}_decisioni.csv')
confronti=pd.read_csv(A/f'{m}_decisioni.csv')
def regole(h,i,market,times):
    def age(x):return np.r_[0,eta(x)[times[1:-1]-1]]
    rel=age(h/i)
    st=rel>=63
    double=st&(age(h)>=63)&(market>0.)
    return rel,st,double
with np.load(A/f'{m}_piani.npz') as prev, np.load(L/f'{m}_nav.npz') as prevL:
    np.testing.assert_array_equal(prevL['days'],days)
    for g in G:
        short,basew,mode,br,cp,shock=(d[g+'_'+k] for k in ['ids','w','mode','br','cap','shock'])
        baseids=np.r_[ix,nc,nc+1][short].astype(int)
        with np.load(P/f'work/W31/privato/distanze/{g}_I.npz') as z:base=z[m]
        dist=base if br.all() else np.where(br[:,None],base,.055)
        h=prevL[key(g,'c1','H')];i=prevL[key(g,'c1','I')]
        market=voti.query("gruppo==@g").sort_values('t').mercato63.to_numpy()
        rel,st,double=regole(h,i,market,mo)
        b=confronti[confronti.gruppo==g].sort_values('t')
        np.testing.assert_array_equal(double,st&(b.stallo.to_numpy()>0)&(b.positivo.to_numpy()>0))
        for end in (36,48,72):
            cut=mo[end]
            for x,y in zip((rel,st,double),regole(h[:cut],i[:cut],market[:end],mo[:end+1])):
                np.testing.assert_array_equal(x[:end],y)
        x,y,q=[prev[g+'_Z_'+field] for field in ('ids','w','q')]
        np.testing.assert_array_equal(y,basew)
        for t in range(82):
            scelte.append(dict(area=m,gruppo=g,t=t,giorno=str(days[mo[t]])[:10],eta_relativa=rel[t],stallo_relativo=int(st[t]),doppio=int(double[t])))
        flags=st[month];qbase=np.tile([1.,0.],(n,1))
        xt=np.where(flags[:,None],x,baseids);qt=np.where(flags[:,None],q,qbase)
        xw=xt.copy();qw=qt.copy()
        xw[double[month]]=baseids[double[month]];qw[double[month]]=[.5,.5]
        for name,plan in [('T',(xt,basew,qt)),('W',(xw,basew,qw))]:
            for k,v in zip(('ids','w','q'),plan):piani[g+'_'+name+'_'+k]=v
            for sc in S:
                run(g,sc,name,plan)
                if g=='FULL':run(g,sc,name,plan,48)
        if g=='FULL' or g.endswith('B'):info(g,len(stats))
assert len(stats)==len(nav)==len(orders)==256
write('esiti',stats);write('decisioni',scelte);write('tagli',controlli)
for name,archive in [('piani',piani),('nav',dict(days=days,**nav)),('ordini',orders)]:
    np.savez_compressed(U/f'{m}_{name}.npz',**archive)
info('OK')
