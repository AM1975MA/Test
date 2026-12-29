"""F12. Conti interni e conti esterni continui. Argomenti F06 F07 F08 F11 uscita area."""
import numpy as np,pandas as pd,sys,time
from pathlib import Path
from contextlib import ExitStack
from motore import prepara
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
mods=['R','K','X','C','CC','A','B','V','D','W']
new=mods+list('PSMUOYFN')
def vota(y,H,times,stall,init,adattivo):
    u=np.array([utilita(v,H,times) for v in y]).T
    r=np.array([np.diff(np.log(v[times])) for v in y]).T
    res=[];log=[];ww=[]
    for t,b in enumerate(times[:-1]):
        k=mature(t,times,b,init)
        if adattivo:k=k[-12:]
        w=np.zeros(82)
        if len(k):
            assert times[k[-1]+1]<=b-5
            w[k]=tempo(k)
            if not adattivo:
                w[k]*=1.+stall[k]
                w/=w.sum()
        def scelta(x):
            if len(k)<(6 if adattivo else 12) or (not adattivo and not stall[t]):return 0
            return np.flatnonzero(x>=x.max()-1.e-12)[0]
        a=w[k]@u[k];b0=w[k]@r[k]
        res.append((scelta(a),scelta(b0)));log.append(np.r_[len(k),times[k[-1]+1] if len(k) else -1,a,b0]);ww.append(w)
    return np.array(res),np.array(log),np.array(ww)
def sostituisci(ids,w,proposta,quando,slot=None):
    out=ids.copy();att=(w>0)&(ids<nc)&(ids>=0)
    if slot is None:
        mask=att&quando[:,None]
        out[mask]=proposta[mask]
    else:
        j=1-slot
        valid=quando&att[:,slot]&(~att[:,j]|(ids[:,j]!=proposta[:,slot]))
        out[valid,slot]=proposta[valid,slot]
    assert not np.any((out[:,0]==out[:,1])&att.all(1))
    return out
aud=[];stima={};diffs=[]
with ExitStack() as stack:
    def get(f,k):return stack.enter_context(np.load(f/f'{m}_{k}.npz'))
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
        for k,pl in [('T',T),('Q',Q)]:
            if k=='Q' and g!='FULL':continue
            np.testing.assert_array_equal(run(g,'c1',k,pl),stored[k])
            stats.pop();orders.pop(key(g,'c1',k));nav.pop(key(g,'c1',k))
        with np.load(U/f'{m}_{g}_fit.npz') as db:
            x={k:db[k] for k in ('t','h','coppie')}
        np.testing.assert_array_equal(x['h'],mo[x['t']]+1)
        first=int(x['t'][0]);row=np.searchsorted(x['h'],np.arange(n),side='right')-1
        plans={};fields={};has=row>=0
        for name in mods+['P','S']:
            ic=mods.index('C' if name in ('P','S') else name)
            proposal=x['coppie'][row.clip(min=0),ic]
            out=sostituisci(ids,w,proposal,has,{'P':0,'S':1}.get(name))
            plans[name]=(out,w,q)
        stall=np.array([b>0 and eta(yh)[b-1]>=63 for b in mo[:-1]])
        firm=np.array([b>=64 and yi[b-1]/yi[b-64]>max(1.,yh[b-1]/yh[b-64]) for b in mo[:-1]])
        def scegli(tag,names,init,adattivo):
            y=[stored[k] for k in names];res,record,wt=vota(y,yh,mo,stall,init,adattivo)
            for t in (36,48,72):
                cut=mo[t];test=vota([v[:cut+1] for v in y],yh[:cut+1],mo[:t+1],stall[:t],init,adattivo)
                for a,b in zip(test,(res,record,wt)):np.testing.assert_array_equal(a,b[:t])
            for name,val in zip(('scelte','voti','pesi'),(res,record,wt)):stima[g+'_'+tag+'_'+name]=val
            fields[tag+'_n']=record[:,0].astype(int);fields[tag+'_fino']=record[:,1].astype(int)
            for j,name in enumerate(['M'] if adattivo else ['F','N']):
                plans[name]=assembla([T if k=='T' else plans[k] for k in names],res[:,j])
                fields[name]=np.array(names)[res[:,j]]
        feature_names=list('CABVDW')
        for k in feature_names:stored[k]=run(g,'c1',k,plans[k])
        scegli('variabili',feature_names,first,True)
        changed=stall[month]
        plans['O']=assembla([T,plans['M']],stall.astype(int))
        plans['U']=(sostituisci(ids,w,plans['M'][0],changed,1),w,q)
        mat=q.copy();add=changed&firm[month]&(q.sum(1)==1)&(q[:,1]<.75)
        mat[add]+=np.array([-.25,.25])
        plans['Y']=(ids,w,mat)
        for k in 'UOY':stored[k]=run(g,'c1',k,plans[k])
        scegli('stallo',list('TUOY'),0,False)
        for t,b in enumerate(mo[:-1]):
            aud.append(dict(area=m,gruppo=g,t=t,giorno=str(days[b])[:10],stall=int(stall[t]),positivo=int(firm[t]),
               **{k:v[t] for k,v in fields.items()}))
        for a,b in [(k,'T') for k in new]+[('F','N'),('M','C'),('C','CC')]:
            changes=diverso(plans[a],T if b=='T' else plans[b])[:-1];jj=np.flatnonzero(changes)
            diffs.append(dict(area=m,gruppo=g,prova=a,base=b,giorni=len(jj),mesi=len(set(month[jj])),mesi_pre=len(set(month[jj][month[jj]<47])),primo=str(days[jj[0]])[:10] if len(jj) else ''))
        assert set(plans)==set(new)
        for name in new:
            pl=plans[name]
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
