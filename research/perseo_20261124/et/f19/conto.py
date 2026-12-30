"""F19. Conti interni e conti esterni continui. Argomenti F06 F07 F08 F13r uscita area."""
import numpy as np,pandas as pd,sys,time
from pathlib import Path
from contextlib import ExitStack
from motore import prepara
from segnali import variabili
from modelli import settori,features,train,politica
NUOVE=list("RDCIFWAP")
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
fam,sector=settori(m)
actions={};holds={}
def run(g,s,name,plan,b=0,events=None,model=None):
    diario=[]
    ids,w,q,flags=plan
    kk=key(g,s,name,b)
    lag,volume,bp,slip=S[s]
    args=(m,ids,w,mode,dist,cp,mo[b])
    cfg=dict(lag=lag,bp=bp,slip=slip,intere=1,volume=volume,shock=shock,variante='E',vincolo='J',quote=q,bm=bm,flags=flags,calc=calc,fit=fit,month=month,stati=events,diario=diario)
    registri=[];att=[]
    if model is not None:cfg.update(decidi=politica(e,name,month,model,registri),attese=att)
    elif events is not None:cfg.update(decidi=lambda z:0)
    y,o,logs,c=sim(*args,mo[-1],**cfg)
    assert c['anticipati']==c['attese_dati']==c['nuovi_gap']==0 and logs[-1]<1e-6
    assert y[0]==10000 and y.min()>0 and (o['day']<mo[-1]).all()
    if name in NUOVE:
        actions[kk]=np.array(registri,dtype=float).reshape(-1,10)
        holds[kk]=np.array(att,dtype=int)
        assert sum(z[3] for z in diario)==c['accorpate']
    if g=='FULL' and s=='c1' and not b:
        cfg.update(stati=None,diario=None,attese=None)
        if model is not None:cfg.update(decidi=politica(e,name,month,model))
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
piani={};audit=[]
with ExitStack() as stack:
    def get(f,k):return stack.enter_context(np.load(f/f'{m}_{k}.npz'))
    prevL=get(L,'nav');pr=get(B,'piani');prevT=get(B,'nav');po=get(B,'ordini')
    gnav=get(Path('sim17r'),'nav');god=get(Path('sim17r'),'ordini')
    for f in (prevL,prevT,gnav):np.testing.assert_array_equal(f['days'],days)
    for ng,g in enumerate(G):
        short,basew,mode,br,cp,shock=(d[g+'_'+k] for k in ['ids','w','mode','br','cap','shock'])
        with np.load(P/f'work/W31/privato/distanze/{g}_I.npz') as z:base=z[m]
        dist=base if br.all() else np.where(br[:,None],base,.055)
        ids,w,q=tuple(pr[g+'_Z_'+v] for v in ('ids','w','q'))
        np.testing.assert_array_equal(w,basew)
        yh=prevL[key(g,'c1','H')]
        calc=variabili(e,yh,prevT[key(g,'c1','Z')])
        with np.load(f'sim17r/{m}_{g}_fit.npz') as r:fit=dict(r)
        flags=np.zeros(n,np.int8)
        models={}
        for name,rNAV,rORD,fl in [('Z',prevT,po,0),('g',gnav,god,6)]:
            for sc,(lag,volume,bp,slip) in S.items():
                ev=[] if name=='Z' and sc[0]=='c' else None
                for st in ([0,48] if g=='FULL' else [0]):
                    kk=key(g,sc,name,st)
                    yy=run(g,sc,name,(ids,w,q,flags+fl),st,ev if st==0 else None)
                    np.testing.assert_array_equal(yy,rNAV[kk])
                    np.testing.assert_array_equal(orders[kk],rORD[kk])
                if ev is None:continue
                kk=key(g,sc,name);ord0=orders[kk]
                z=np.array([v[0] for v in ev]).reshape(-1,9)
                x=np.array([features(e,v[0]) for v in ev]).reshape(-1,23)
                y=np.full((len(ev),7),np.nan);fees=np.full((len(ev),3),np.nan);dur=fees.copy()
                for i,(v,snap) in enumerate(ev):
                    h,k,a,b,prev=v[:5]
                    if k+10>mo[-1]:continue
                    def gross(j):
                        return (e['op'][k+3,j]+e['div'][k+1:k+4,j].sum())/e['op'][k,j]
                    y[i,0]=gross(a)-gross(b)
                    for col,wait in enumerate([0,1,3,5]):
                        att=[]
                        path,executed,logs,c=sim(m,ids,w,mode,dist,cp,k,k+10,lag=lag,bp=bp,slip=slip,intere=1,volume=volume,shock=shock,variante='E',vincolo='J',quote=q,bm=bm,flags=flags,calc=calc,fit=fit,month=month,ripresa=snap,decidi=lambda t:wait if t[1]==k else 0,attese=att)
                        assert c['anticipati']==c['attese_dati']==c['nuovi_gap']==0 and logs[-1]<1e-6
                        if wait==0:
                            np.testing.assert_array_equal(path,nav[kk][k:k+11])
                            np.testing.assert_array_equal(executed,ord0[(ord0['day']>=k)&(ord0['day']<k+10)])
                            final=path[-1];cost=executed['fee'].sum()
                        else:
                            assert 1<=len(att)<=wait and att==list(range(k,k+len(att)))
                            delta=(path[-1]-final)/prev
                            y[i,col]=delta
                            y[i,col+3]=delta*(2 if (delta>0 and x[i,15]>=1.25) or (delta<0 and x[i,16]>=1.25) else 1)
                            fees[i,col-1]=(cost-executed['fee'].sum())/prev
                            dur[i,col-1]=len(att)
                mod=train(z,x,y,mo,fam)
                obj,fn=mod
                for j,v in enumerate(ev):
                    h,k,a,b=v[0][:4];t=month[h]
                    if obj['count'][t,0]>=12:np.testing.assert_allclose(fn(t,x[j],a,b),obj['pred'][j],atol=1.e-13)
                models[sc[-1]]=mod
                if g=='FULL':
                    for cut in (36,48,72):
                        sel=z[:,1]<mo[cut];out=y[sel].copy();out[z[sel,1]+10>mo[cut]]=np.nan
                        check=train(z[sel],x[sel],out,mo,fam,cut)[0]
                        for ar in ('coef','selection','count'):np.testing.assert_array_equal(check[ar],obj[ar][:cut])
                        np.testing.assert_allclose(check['pred'],obj['pred'][sel],atol=1.e-13)
                    info(sc,len(ev),'eventi')
                np.savez_compressed(U/f'{m}_{g}_{sc}_fit.npz',z=z,x=x,y=y,fees=fees,dur=dur,fam=fam,sector=sector,**obj)
        for name in NUOVE:
            for sc in S:
                pl=(ids,w,q,flags+(6 if name=='P' else 0))
                run(g,sc,name,pl,model=models[sc[-1]])
                if g=='FULL':run(g,sc,name,pl,48,model=models[sc[-1]])
        if g=='FULL' or g.endswith('B'):info(g,len(stats))
assert len(stats)==len(nav)==len(orders)==128*(len(NUOVE)+2)
write('esiti',stats);write('tagli',controlli)
for name,archive in [('azioni',actions),('attese',holds),('nav',dict(days=days,**nav)),('ordini',orders)]:
    np.savez_compressed(U/f'{m}_{name}.npz',**archive)
info('OK')
