"""F10. Argomenti radice F06, F07, F08, F09, uscita, mercato."""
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
wk=pd.read_csv(U/f'{m}_settimane.csv')[['gruppo','h','segnale','extra']]
def contesto(h,i,mo):
    state=np.zeros((len(mo)-1,4),int)
    for t,b in enumerate(mo[:-1]):
        k=b-1
        if k<0:continue
        state[t,3]=int(eta(h[:b])[-1]>=63)
        if k>=63:state[t,0]=i[k]>i[k-63]
        for j,c in [(63,1),(21,2)]:
            if k>=j:state[t,c]=(h[k]/h[k-j])<(i[k]/i[k-j])
    return state
def rientro(quota,signal,immediato=False):
    q=quota.copy();delta=np.zeros(n)
    for a,b in zip(mo,mo[1:]):
        if q[a,1]==0:continue
        assert np.all(q[a:b]==q[a]) and q[a].sum()==1
        spent=np.minimum(q[a,1],(1 if immediato else .25)*np.cumsum(signal[a:b]))
        delta[a:b]=spent
    q[:,0]+=delta;q[:,1]-=delta
    return q
def selezione(paths,state,times):
    # Serie H, Z, J, G, E già emesse e simulate in conti separati.
    g=np.stack([np.log(y[times[1:]]/y[times[:-1]]) for y in paths],axis=1)
    regret=np.maximum(0.,g[:,:2].max(1)[:,None]-g)
    lost=np.where(g[:,0:1]>=np.log1p(.1),np.maximum(0.,g[:,0:1]-g),0.)
    e=g-regret-lost
    sel=[];mat=[];weights=[]
    for t,h in enumerate(times[:-1]):
        j=mature(t,times,h)
        w=np.zeros(82);u=np.zeros(5);r=np.zeros(5)
        if len(j):
            assert times[j[-1]+1]<=h-5
            w[j]=tempo(j)*np.exp2(-(state[j]!=state[t]).sum(1));w/=w.sum()
            u=w[j]@e[j];r=w[j]@g[j]
        def scelta(x,ix):
            if len(j)<12:return 1
            return next(i for i in ix if x[i]>=max(x[ix])-1e-12)
        order=[1,0,2,3,4]
        sel.append([scelta(u,order),scelta(r,order),scelta(u,order[:4]),scelta(u,order[:3])])
        mat.append(np.r_[len(j),times[j[-1]+1] if len(j) else -1,u,r])
        weights.append(w)
    return np.array(sel),np.stack(mat),np.stack(weights)
def assembla(plans,who):
    return tuple(np.stack(v,axis=1)[np.arange(n),who[month]] for v in zip(*plans))
def diverso(plan,ref):
    idx,w,q=plan;x,y,z=ref
    return ((idx!=x)&((w>0)|(y>0))).any(1)|(w!=y).any(1)|(q!=z).any(1)
stima={};coincidenze=[];rientri=[]
with np.load(A/f'{m}_piani.npz') as prev, np.load(L/f'{m}_nav.npz') as prevL, np.load(A/f'{m}_nav.npz') as prevZ:
    np.testing.assert_array_equal(prevL['days'],days);np.testing.assert_array_equal(prevZ['days'],days)
    for g in G:
        short,basew,mode,br,cp,shock=(d[g+'_'+k] for k in ['ids','w','mode','br','cap','shock'])
        baseids=np.r_[ix,nc,nc+1][short].astype(int)
        with np.load(P/f'work/W31/privato/distanze/{g}_I.npz') as z:base=z[m]
        dist=base if br.all() else np.where(br[:,None],base,.055)
        yh=prevL[key(g,'c1','H')];yi=prevL[key(g,'c1','I')];yz=prevZ[key(g,'c1','Z')]
        state=contesto(yh,yi,mo)
        ids,w,q=[prev[g+'_Z_'+field] for field in ('ids','w','q')]
        np.testing.assert_array_equal(w,basew)
        H=(baseids,basew,np.tile([1.,0.],(n,1)))
        Z=(ids,w,q)
        assist=(state[:,:3].sum(1)==3)&(q[mo[:-1]].sum(1)==1)
        jq=q.copy()
        flag=assist[month]
        jq[flag,1]=np.where(q[flag,1]==0,.5,.75)
        jq[flag,0]=1-jq[flag,1]
        dates=wk[wk.gruppo==g]
        yes=np.zeros(n,bool);extra=yes.copy()
        yes[dates.h.to_numpy()]=dates.segnale.to_numpy()
        extra[dates.h.to_numpy()]=dates.extra.to_numpy()
        plans=dict(J=(ids,w,jq),G=(ids,w,rientro(jq,yes)),D=(ids,w,rientro(jq,yes,True)),
                   R=(ids,w,rientro(q,yes)),E=(ids,w,rientro(jq,yes|extra)))
        for k in 'GDRE':
            origq=q if k=='R' else jq
            modified=plans[k][2]
            for t,(a,b) in enumerate(zip(mo,mo[1:])):
                if origq[a,1]==0:continue
                falls=np.diff(np.r_[origq[a,1],modified[a:b,1]])<0
                ix0=np.flatnonzero(falls)+a
                rientri.append(dict(area=m,gruppo=g,regola=k,t=t,mese=str(days[a])[:7],iniziale=origq[a,1],
                     finale=modified[b-1,1],riduzioni=falls.sum(),prima=str(days[ix0[0]])[:10] if len(ix0) else '',
                     solo_extra=int((extra[ix0]&~yes[ix0]).sum()),sedute_cambiate=(modified[a:b,1]!=origq[a,1]).sum()))
        paths=[yh,yz]+[run(g,'c1',k,plans[k]) for k in 'JGE']
        if g=='FULL':
            for name,plan,y in [('H',H,yh),('Z',Z,yz)]:
                np.testing.assert_array_equal(run(g,'c1',name,plan),y)
                stats.pop();orders.pop(key(g,'c1',name));nav.pop(key(g,'c1',name))
        win,values,wt=selezione(paths,state,mo)
        for end in (36,48,72):
            cut=mo[end]
            states=contesto(yh[:cut],yi[:cut],mo[:end+1])
            np.testing.assert_array_equal(states,state[:end])
            check=selezione([v[:cut+1] for v in paths],states,mo[:end+1])
            for t,x in zip(check,(win,values,wt)):np.testing.assert_array_equal(t,x[:end])
        stima[g+'_pesi']=wt;stima[g+'_scelte']=win;stima[g+'_stime']=values
        for j,k in enumerate('FNKV'):plans[k]=assembla([H,Z,plans['J'],plans['G'],plans['E']],win[:,j])
        for t in range(82):
            rec=dict(area=m,gruppo=g,t=t,giorno=str(days[mo[t]])[:10],positivo=state[t,0],dietro63=state[t,1],dietro21=state[t,2],stallo=state[t,3],
                     Z_indice=q[mo[t],1],J_indice=jq[mo[t],1],sostegno=int(assist[t]),n=int(values[t,0]),ultimo=int(values[t,1]),attesa=int(mo[t]-values[t,1]) if values[t,0] else np.nan)
            rec.update(dict(zip(['u_'+a for a in 'HZJGE']+['r_'+a for a in 'HZJGE'],values[t,2:])))
            rec.update({k:'HZJGE'[int(win[t,j])] for j,k in enumerate('FNKV')})
            scelte.append(rec)
        for name,plan in plans.items():
            for k,v in zip(('ids','w','q'),plan):piani[g+'_'+name+'_'+k]=v
            for s in S:
                if not(s=='c1' and name in ('J','G','E')):run(g,s,name,plan)
                if g=='FULL':run(g,s,name,plan,48)
        refs={**plans,'H':H,'Z':Z}
        for k,r in [('F',i) for i in 'HZJNKVGE']+[('J','Z'),('R','Z'),('G','J'),('D','G'),('E','G'),('V','Z')]:
            diff=diverso(refs[k],refs[r])[:-1]
            coincidenze.append(dict(area=m,gruppo=g,prova=k,base=r,giorni=int(diff.sum()),mesi=int(len(set(month[:-1][diff]))),
                                      mesi_pre=int(len(set(month[:-1][diff])&set(range(47))))))
        info(g,len(stats))
assert len(stats)==len(nav)==len(orders)==1152
write('esiti',stats);write('decisioni',scelte);write('tagli',controlli);write('rientri',rientri);write('differenze',coincidenze)
for name,archive in [('pesi',stima),('piani',piani),('nav',dict(days=days,**nav)),('ordini',orders)]:
    np.savez_compressed(U/f'{m}_{name}.npz',**archive)
info('OK')
