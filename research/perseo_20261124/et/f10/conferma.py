"""F10B. Argomenti radice F06, F07, F08, F10, uscita, mercato."""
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
def rientro(quota,signal,immediato=False):
    q=quota.copy();delta=np.zeros(n)
    for a,b in zip(mo,mo[1:]):
        if q[a,1]==0:continue
        assert np.all(q[a:b]==q[a]) and q[a].sum()==1
        spent=np.minimum(q[a,1],(1 if immediato else .25)*np.cumsum(signal[a:b]))
        delta[a:b]=spent
    q[:,0]+=delta;q[:,1]-=delta
    return q
wk=pd.read_csv(A/f'{m}_settimane.csv')[['gruppo','h','segnale']]
def criterio(hv,iv,dates):
    out=np.zeros(len(hv),bool)
    hh=dates[(dates>=127)&(dates<len(hv))]
    out[hh]=(hv[hh-1]/hv[hh-127])>(iv[hh-1]/iv[hh-127])
    return out
rientri=[]
with np.load(A/f'{m}_piani.npz') as prev, np.load(L/f'{m}_nav.npz') as prevL:
    np.testing.assert_array_equal(prevL['days'],days)
    for g in G:
        mode,br,cp,shock=(d[g+'_'+k] for k in ['mode','br','cap','shock'])
        with np.load(P/f'work/W31/privato/distanze/{g}_I.npz') as z:base=z[m]
        dist=base if br.all() else np.where(br[:,None],base,.055)
        yh=prevL[key(g,'c1','H')];yi=prevL[key(g,'c1','I')]
        ix0=wk[(wk.gruppo==g)&(wk.segnale==1)].h.to_numpy()
        allow=criterio(yh,yi,ix0)
        for t in (36,48,72):
            cut=mo[t]
            np.testing.assert_array_equal(allow[:cut],criterio(yh[:cut],yi[:cut],ix0))
        ids,w,q=[prev[g+'_J_'+field] for field in ('ids','w','q')]
        for h in ix0:scelte.append(dict(area=m,gruppo=g,h=h,giorno=str(days[h])[:10],attivo=int(allow[h]),indice_J=q[h,1]))
        for name in 'CT':
            qq=rientro(q,allow,name=='T')
            plan=ids,w,qq
            for k,v in zip(('ids','w','q'),plan):piani[g+'_'+name+'_'+k]=v
            for t,(a,b) in enumerate(zip(mo,mo[1:])):
                if q[a,1]==0:continue
                falls=np.diff(np.r_[q[a,1],qq[a:b,1]])<0
                ix1=np.flatnonzero(falls)+a
                rientri.append(dict(area=m,gruppo=g,regola=name,t=t,mese=str(days[a])[:7],iniziale=q[a,1],
                     finale=qq[b-1,1],riduzioni=falls.sum(),prima=str(days[ix1[0]])[:10] if len(ix1) else '',solo_extra=0,
                     sedute_cambiate=(qq[a:b,1]!=q[a,1]).sum()))
            for sc in S:
                run(g,sc,name,plan)
                if g=='FULL':run(g,sc,name,plan,48)
        if g=='FULL' or g.endswith('B'):info(g,len(stats))
assert len(stats)==len(nav)==len(orders)==256
write('esiti',stats);write('conferme',scelte);write('tagli',controlli);write('rientri',rientri)
for name,archive in [('piani',piani),('nav',dict(days=days,**nav)),('ordini',orders)]:
    np.savez_compressed(U/f'{m}_{name}.npz',**archive)
info('OK')
