"""F09. Argomenti radice F06, F07, F08, uscita, mercato."""
import numpy as np,pandas as pd,sys,time
from pathlib import Path
from motore import prepara
from criteri import G,S,tempo,utilita,mature,eta
assert __debug__
P,L,F,U=map(Path,sys.argv[1:5])
m=sys.argv[5]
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
def vota(y,state,times):
    # Le colonne sono H L P Q. Gli esiti si chiudono solo alle aperture successive.
    H=y[0]
    a=np.stack([utilita(v,H,times) for v in y],axis=1)
    c=np.stack([np.log(v[times[1:]]/v[times[:-1]]) for v in y],axis=1)
    sel=[];registro=[];wts=[]
    for t,h in enumerate(times[:-1]):
        j=mature(t,times,h)
        w=np.zeros(82)
        u=np.zeros(4);r=np.zeros(4)
        if len(j):
            assert times[j[-1]+1]<=h-5
            w[j]=tempo(j)*np.exp2(-(state[j]!=state[t]).sum(1));w/=w.sum()
            u=w[j]@a[j];r=w[j]@c[j]
        def scelta(x):
            if len(j)<12:return 1
            return np.flatnonzero(x>=x.max()-1.e-12)[0]
        sel.append([scelta(u),scelta(r),scelta(u[[0,1,3]])])
        if sel[-1][2]==2:sel[-1][2]=3
        wts.append(w)
        registro.append(np.r_[len(j),times[j[-1]+1] if len(j) else -1,u,r])
    return np.array(sel),np.stack(registro),np.stack(wts)
def aggiungi(g,name,plan):
    for k,v in zip(('ids','w','q'),plan):piani[g+'_'+name+'_'+k]=v
def componi(plans,win):
    # Il piano selezionato al primo giorno aggiorna le posizioni solo alle loro reali date.
    return tuple(np.stack(v,axis=1)[np.arange(n),win[month]] for v in zip(*plans))
def diverso(plan,ref):
    idx,w,q=plan;x,y,z=ref
    return ((idx!=x)&((w>0)|(y>0))).any(1)|(w!=y).any(1)|(q!=z).any(1)
def misura(t):
    v=mo[t]-1;u=v-63
    if u<0:return np.nan,np.nan
    def rend(j):
        if not (e['ok'][u,j] and e['ok'][v,j] and e['op'][u,j]>0 and e['op'][v,j]>0):return np.nan
        return (e['op'][v,j]+e['div'][u+1:v+1,j].sum())/e['op'][u,j]-1
    mercato=rend(bm)
    idx=basew[mo[t]]>0
    if not idx.any():return mercato,np.nan
    ret=[rend(int(j)) for j in baseids[mo[t],idx]]
    return mercato,np.average(ret,weights=basew[mo[t],idx])-mercato
interventi=[];stima={};coincidenze=[]
voti=pd.read_csv(L/f'{m}_decisioni.csv')
with np.load(F/f'{m}_nav.npz') as prev, np.load(L/f'{m}_nav.npz') as prevL:
    np.testing.assert_array_equal(prev['days'],days);np.testing.assert_array_equal(prevL['days'],days)
    for g in G:
        short,basew,mode,br,cp,shock=(d[g+'_'+k] for k in ['ids','w','mode','br','cap','shock'])
        baseids=np.r_[ix,nc,nc+1][short].astype(int)
        with np.load(P/f'work/W31/privato/distanze/{g}_I.npz') as z:base=z[m]
        dist=base if br.all() else np.where(br[:,None],base,.055)
        with np.load(U/f'{m}_{g}_fit.npz') as q:z=dict(q)
        yH=prev[key(g,'c1','H')];yL=prevL[key(g,'c1','L')]
        np.testing.assert_array_equal(yH,prevL[key(g,'c1','H')])
        q0=np.tile([1.,0.],(n,1))
        months=np.arange(82)
        ages=np.r_[0,eta(yH)[mo[1:82]-1]]
        stall=ages>=63
        mk,adv=np.array([misura(t) for t in months]).T
        isL=(mk>0)&(adv<=1.e-12)
        qL=np.c_[1-.5*isL,.5*isL]
        np.testing.assert_array_equal(qL,voti.query('gruppo==@g').sort_values('t')[['H_L','I_L']].to_numpy())
        qQ=qL.copy();qQ[stall&(mk<=0)]=[.5,0]
        state=np.c_[stall,mk>0,isL]
        H=(baseids,basew,q0);lp=(baseids,basew,qL[month])
        plans={}
        for i,k in enumerate('BMU'):
            fixed=baseids.copy();wf=basew.copy();partial=baseids.copy()
            for r,(a,b) in enumerate(zip(z['h'],np.r_[z['h'][1:],n])):
                f,l=z['ends'][r:r+2]
                proj=np.full(nc+2,np.nan)
                proj[z['ids'][f:l]]=z['score'][f:l,i]
                first,second=z['coppie'][r,i]
                assert a==mo[z['t'][r]]+1
                fixed[a:b]=[first,second];wf[a:b]=.5
                t=np.arange(a,b)
                duo=(basew[t].min(1)>0)
                poss=duo&(basew[t,1]<=basew[t,0])&(baseids[t]!=first).all(1)&(proj[first]>proj[baseids[t,1]])
                partial[t[poss],1]=first
                interventi.append(dict(area=m,gruppo=g,regola='H'+k,t=z['t'][r],giorno=str(days[a])[:10],
                   piani=len(t),doppio=int(duo.sum()),primo_minore=int((duo&(basew[t,0]<basew[t,1])).sum()),sostituzioni=poss.sum(),quota=basew[t[poss],1].sum()))
            if k=='B':plans[k]=fixed,wf,q0
            plans['H'+k]=partial,basew,q0
        plans['P']=np.where(stall[month,None],plans['HB'][0],baseids),basew,q0
        plans['Q']=baseids,basew,qQ[month]
        # I piani fissi emettono i percorsi interni cronologici prima dell'uso nel secondo livello.
        yP=run(g,'c1','P',plans['P']);yQ=run(g,'c1','Q',plans['Q'])
        if g=='FULL':
            for name,plan,y in [('H',H,yH),('L',lp,yL)]:
                np.testing.assert_array_equal(run(g,'c1',name,plan),y)
                stats.pop();orders.pop(key(g,'c1',name));nav.pop(key(g,'c1',name))
        paths=[yH,yL,yP,yQ]
        win,values,wt=vota(paths,state,mo)
        for end in (36,48,72):
            cut=mo[end]
            check=vota([v[:cut+1] for v in paths],state[:end],mo[:end+1])
            for t,x in zip(check,(win,values,wt)):np.testing.assert_array_equal(t,x[:end])
        stima[g+'_pesi']=wt;stima[g+'_scelte']=win;stima[g+'_stime']=values
        for j,k in enumerate('ZYX'):plans[k]=componi([H,lp,plans['P'],plans['Q']],win[:,j])
        for t in months:
            rec=dict(area=m,gruppo=g,t=t,giorno=str(days[mo[t]])[:10],eta=ages[t],stallo=int(stall[t]),positivo=int(mk[t]>0),L=int(isL[t]),
                     Q_cassa=int(qQ[t].sum()<1),n=int(values[t,0]),ultimo=int(values[t,1]),attesa=int(mo[t]-values[t,1]) if values[t,0] else np.nan)
            rec.update(dict(zip(['u_'+a for a in 'HLPQ']+['r_'+a for a in 'HLPQ'],values[t,2:])))
            rec.update({k:'HLPQ'[int(win[t,j])] for j,k in enumerate('ZYX')})
            scelte.append(rec)
        for name,plan in plans.items():
            aggiungi(g,name,plan)
            for s in S:
                if not(s=='c1' and name in ('P','Q')):run(g,s,name,plan)
                if g=='FULL':run(g,s,name,plan,48)
        for k,r,p2 in [('Z','H',H),('Z','L',lp),('Z','X',plans['X']),('Z','Y',plans['Y']),('P','H',H),('Q','L',lp),('HB','HM',plans['HM']),('HB','HU',plans['HU'])]:
            dff=diverso(plans[k],p2)[:-1]
            coincidenze.append(dict(area=m,gruppo=g,prova=k,base=r,giorni=int(dff.sum()),mesi=int(len(set(month[:-1][dff])))))
        assert len(plans)==9
        info(g,len(stats))
assert len(stats)==len(nav)==len(orders)==1152
write('esiti',stats);write('decisioni',scelte);write('tagli',controlli);write('interventi',interventi);write('differenze',coincidenze)
for name,archive in [('pesi',stima),('piani',piani),('nav',dict(days=days,**nav)),('ordini',orders)]:
    np.savez_compressed(U/f'{m}_{name}.npz',**archive)
info('OK')
