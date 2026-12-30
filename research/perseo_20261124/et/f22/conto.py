"""F22. Conti interni e conti esterni continui. Argomenti F06 F07 F08 F13r uscita area."""
import numpy as np,pandas as pd,sys,time
from pathlib import Path
from contextlib import ExitStack
from motore import prepara
from segnali import variabili
from modelli import stato,stima,politica,esiti,scegli,NUOVE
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
esterni={}
actions={};holds={}
def run(g,s,name,plan,b=0,events=None,model=None):
    diario=[]
    ids,w,q,flags=plan
    kk=key(g,s,name,b)
    lag,volume,bp,slip=S[s]
    args=(m,ids,w,mode,dist,cp,mo[b])
    cfg=dict(lag=lag,bp=bp,slip=slip,intere=1,volume=volume,shock=shock,variante='E',vincolo='J',quote=q,bm=bm,flags=flags,calc=calc,fit=fit,month=month,stati=events,diario=diario)
    registri=[];att=[]
    if model is not None:cfg.update(decidi=politica(e,name,month,model,bp,age,registri),attese=att)
    elif events is not None:cfg.update(decidi=lambda z:1.)
    y,o,logs,c=sim(*args,mo[-1],**cfg)
    assert c['anticipati']==c['attese_dati']==c['nuovi_gap']==0 and logs[-1]<1e-6
    assert y[0]==10000 and y.min()>0 and (o['day']<mo[-1]).all()
    if name in NUOVE:
        actions[kk]=np.array(registri,dtype=float).reshape(-1,24)
        holds[kk]=np.array(att,dtype=int).reshape(-1,9)
        assert sum(z[3] for z in diario)==c['accorpate']
    if name=='g':
        np.testing.assert_array_equal(y,nav[kk]);np.testing.assert_array_equal(o,orders[kk])
        return y
    if events is not None and name=='P':
        assert len(registri)==len(events)
        rami=np.full((len(events),3,11),np.nan);spese=np.full((len(events),3),np.nan)
        for i,(z0,snap) in enumerate(events):
            h,k=z0[:2]
            if k+10>mo[-1]:continue
            for j,u in enumerate([1.,0.,.5]):
                cfg2=cfg.copy()
                cfg2.update(stati=None,diario=None,ripresa=snap,attese=None,decidi=lambda a:u if a[1]==k else 1.)
                yy,oo,ll,cc=sim(*args[:-1],k,k+10,**cfg2)
                assert ll[-1]<1.e-6 and cc['anticipati']==cc['nuovi_gap']==cc['attese_dati']==0
                rami[i,j]=yy;spese[i,j]=oo['fee'].sum()
                if u==registri[i][9]:
                    nxt=events[i+1][0][1] if i+1<len(events) else mo[-1]
                    end=min(nxt,k+10)
                    assert np.array_equal(yy[:end-k+1],y[k:end+1])
                    assert np.array_equal(oo[oo['day']<end],o[(o['day']>=k)&(o['day']<end)])
        esterni[kk]=rami;esterni[kk+'_spesa']=spese
    if g=='FULL' and s=='c1' and not b:
        cfg.update(stati=None,diario=None,attese=None)
        if model is not None:cfg.update(decidi=politica(e,name,month,model,bp,age))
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
    ref=pd.read_csv(f'sim21/{m}_esiti.csv').set_index('chiave',drop=False)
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
        pl=ids,w,q,flags
        for sc in ('c1','c2'):
            kk=key(g,sc,'g');refg=nav[kk];og=orders[kk];age=eta(refg)
            lag,volume,bp,slip=S[sc]
            ev=[]
            run(g,sc,'g',pl,events=ev)
            z=np.array([v[0] for v in ev]).reshape(-1,9)
            x=np.zeros((len(ev),26));st=np.zeros((len(ev),8))
            y=np.full((len(ev),6),np.nan);fees=np.full((len(ev),3),np.nan)
            rami=np.full((len(ev),3,11),np.nan)
            for i,(v,snap) in enumerate(ev):
                h,k,a,dest,prev=v[:5]
                x[i],st[i]=stato(e,v,age,bp)
                if k+10>mo[-1]:continue
                for j,u in enumerate([1.,0.,.5]):
                    att=[]
                    path,executed,logs,c=sim(m,ids,w,mode,dist,cp,k,k+10,lag=lag,bp=bp,slip=slip,intere=1,volume=volume,shock=shock,variante='E',vincolo='J',quote=q,bm=bm,flags=flags,calc=calc,fit=fit,month=month,ripresa=snap,decidi=lambda t:u if t[1]==k else 1.,attese=att)
                    assert c['anticipati']==c['attese_dati']==c['nuovi_gap']==0 and logs[-1]<1e-6
                    if j==0:
                        np.testing.assert_array_equal(path,refg[k:k+11])
                        np.testing.assert_array_equal(executed,og[(og['day']>=k)&(og['day']<k+10)])
                    else:assert att and min(l[1] for l in att)==k and max(l[1] for l in att)<k+5
                    rami[i,j]=path;fees[i,j]=executed['fee'].sum()
                y[i]=esiti(refg,rami[i],k,prev)
            model=stima(z,x,y,mo)
            acommon=np.array([[scegli(v,t,r) for v in NUOVE] for t,r in zip(st,model['pred'])]).reshape(-1,len(NUOVE))
            if g=='FULL':
                for cut in (24,36,47,48,60,72):
                    mask=z[:,0]<mo[cut];out=y[mask].copy();out[z[mask,1]+10>mo[cut]]=np.nan
                    test=stima(z[mask],x[mask],out,mo,cut)
                    for ar in ('count','coef','choice'):np.testing.assert_array_equal(test[ar],model[ar][:cut])
                    for ar in ('test','pred'):np.testing.assert_array_equal(test[ar],model[ar][mask])
                info('stima',sc,len(z))
            np.savez_compressed(U/f'{m}_{g}_{sc}_fit.npz',z=z,x=x,st=st,y=y,fees=fees,rami=rami,azioni=acommon,**model)
            for name in NUOVE:
                for scenario in [sc,'s'+sc[-1]]:
                    run(g,scenario,name,pl,model=model,events=[] if g=='FULL' and name=='P' else None)
                    if g=='FULL':run(g,scenario,name,pl,48,model=model)
        if g=='FULL' or g.endswith('B'):info(g,len(stats))
assert len(stats)==len(nav)==len(orders)==128*(len(NUOVE)+2)
write('esiti',stats);write('tagli',controlli)
for name,archive in [('azioni',actions),('limiti',holds),('rami',esterni),('nav',dict(days=days,**nav)),('ordini',orders)]:
    np.savez_compressed(U/f'{m}_{name}.npz',**archive)
info('OK')
