"""F17. Conti interni e conti esterni continui. Argomenti F06 F07 F08 F13r uscita area."""
import numpy as np,pandas as pd,sys,time
from pathlib import Path
from contextlib import ExitStack
from motore import prepara
from segnali import variabili,finale,train,vota,V,SC,NUOVE,commissioni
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
def run(g,s,name,plan,b=0,events=None):
    diario=[]
    ids,w,q,flags=plan
    kk=key(g,s,name,b)
    lag,volume,bp,slip=S[s]
    args=(m,ids,w,mode,dist,cp,mo[b])
    cfg=dict(lag=lag,bp=bp,slip=slip,intere=1,volume=volume,shock=shock,variante='E',vincolo='J',quote=q,bm=bm,flags=flags,calc=calc,fit=fit,month=month,raccolta=events,diario=diario)
    y,o,logs,c=sim(*args,mo[-1],**cfg)
    assert c['anticipati']==c['attese_dati']==c['nuovi_gap']==0 and logs[-1]<1e-6
    assert y[0]==10000 and y.min()>0 and (o['day']<mo[-1]).all()
    if name!='Z':
        azioni[kk]=np.array(diario).reshape(-1,10)
        assert sum(z[3] for z in diario)==c['accorpate']
    if g=='FULL' and s=='c1' and not b:
        cfg.update(raccolta=None,diario=None)
        for t in (36,48,72):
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
def assembla(plans,who):
    return tuple(np.stack(v,axis=1)[np.arange(n),who[month]] for v in zip(*plans))
def diverso(pl,ref):
    idx,w,q,a=pl;x,y,z,b=ref
    return ((idx!=x)&((w>0)|(y>0))).any(1)|(w!=y).any(1)|(q!=z).any(1)|(a!=b)
aud=[];stima={};diffs=[];azioni={}
with ExitStack() as stack:
    def get(f,k):return stack.enter_context(np.load(f/f'{m}_{k}.npz'))
    prevL=get(L,'nav');pr=get(B,'piani');prevT=get(B,'nav')
    po=get(B,'ordini')
    for f in (prevL,prevT):np.testing.assert_array_equal(f['days'],days)
    for ng,g in enumerate(G):
        short,basew,mode,br,cp,shock=(d[g+'_'+k] for k in ['ids','w','mode','br','cap','shock'])
        with np.load(P/f'work/W31/privato/distanze/{g}_I.npz') as z:base=z[m]
        dist=base if br.all() else np.where(br[:,None],base,.055)
        def leggi(ar,k):return tuple(ar[g+'_'+k+'_'+v] for v in ('ids','w','q'))+(np.zeros(n,np.int8),)
        T=leggi(pr,'Z');ids,w,q,_=T
        np.testing.assert_array_equal(w,basew)
        yh=prevL[key(g,'c1','H')]
        stored={('Z',s):prevT[key(g,s,'Z')] for s in ('c1','c2')}
        calc=variabili(e,yh,stored['Z','c1']);fit=None
        events=[]
        for s in ('c1','c2'):
            kk=key(g,s,'Z')
            np.testing.assert_array_equal(run(g,s,'Z',T,events=events if s=='c1' else None),stored['Z',s])
            np.testing.assert_array_equal(orders[kk],po[kk])
            stats.pop();orders.pop(kk);nav.pop(kk)
        a=finale(e,events)
        fit=train(a,mo)
        np.savez_compressed(U/f'{m}_{g}_fit.npz',**a,**fit)
        plans={name:(ids,w,q,np.full(n,j,np.int8)) for j,name in enumerate(V)}
        for k in V[1:]:
            for s in ('c1','c2'):stored[k,s]=run(g,s,k,plans[k])
        y=np.array([[stored[k,s] for k in V] for s in ('c1','c2')])
        costs=np.array([commissioni(stored[k,'c1'],(po if k=='Z' else orders)[key(g,'c1',k)],mo) for k in V]).T
        pred=vota(y,yh,costs,mo)
        for t in (36,48,72):
            cut=mo[t];test=vota(y[:,:,:cut+1],yh[:cut+1],costs[:t],mo[:t+1])
            for k,val in test.items():np.testing.assert_array_equal(val,pred[k][:t])
            if g=='FULL':
                c=np.searchsorted(a['k'],cut)
                aa={k:v[:c] for k,v in a.items() if k!='legs'}
                aa['y']=aa['y'].copy()
                aa['y'][aa['k']+1>cut]=np.nan
                z0=train(aa,mo[:t+1])
                for k,val in z0.items():np.testing.assert_array_equal(val,fit[k][:len(val)])
        for name,val in pred.items():stima[g+'_'+name]=val
        record=pred['voti'];res=pred['scelte']
        fields={}
        for j,name in enumerate(SC):
            plans[name]=assembla([plans[k] for k in V],res[:,j])
            fields[name]=np.array(V)[res[:,j]]
        for t,b in enumerate(mo[:-1]):
            aud.append(dict(area=m,gruppo=g,t=t,giorno=str(days[b])[:10],n=int(record[t,0]),ultimo=int(record[t,1]),
                 forti=int(record[t,2]),ammessi=int(record[t,-len(V):].sum()),
                 **{k:int(v[t]) if k not in SC else v[t] for k,v in fields.items()}))
        for a,b in [(k,'Z') for k in NUOVE]+[('P','N'),('P','C'),('C','N'),('b','a'),('j','i'),('g','R'),('u','g')]:
            changes=diverso(plans[a],plans[b])[:-1];jj=np.flatnonzero(changes)
            diffs.append(dict(area=m,gruppo=g,prova=a,base=b,giorni=len(jj),mesi=len(set(month[jj])),mesi_pre=len(set(month[jj][month[jj]<47])),primo=str(days[jj[0]])[:10] if len(jj) else ''))
        assert set(plans)==set(NUOVE+list('Z'))
        for name in NUOVE:
            pl=plans[name]
            assert np.array_equal(pl[0],ids) and np.array_equal(pl[1],w)
            assert (pl[2]>=0).all() and (pl[2].sum(1)<=1).all()
            for tag,val in zip(('ids','w','q','f'),pl):piani[g+'_'+name+'_'+tag]=val
            for sc in S:
                if (name,sc) not in stored:run(g,sc,name,pl)
                if g=='FULL':run(g,sc,name,pl,48)
        if g=='FULL' or g.endswith('B'):info(g,len(stats))
assert len(stats)==len(nav)==len(orders)==128*len(NUOVE)
for what,source in [('nav',nav),('ordini',orders)]:
    with np.load(U.parent/f'sim17/{m}_{what}.npz') as prev:
        for kk,val in source.items():
            if kk.endswith('_R'):np.testing.assert_array_equal(val,prev[kk])
write('esiti',stats);write('decisioni',aud);write('tagli',controlli);write('differenze',diffs)
for name,archive in [('azioni',azioni),('pesi',stima),('piani',piani),('nav',dict(days=days,**nav)),('ordini',orders)]:
    np.savez_compressed(U/f'{m}_{name}.npz',**archive)
info('OK')
