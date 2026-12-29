"""F11. Argomenti radice F06, F07, F08, F09, F10, uscita, mercato."""
import numpy as np,pandas as pd,sys,time
from pathlib import Path
from contextlib import ExitStack
from motore import prepara
from criteri import G,S,tempo,utilita,mature,eta
assert __debug__
P,L,F,A,B,U=map(Path,sys.argv[1:7])
m=sys.argv[7]
assert m in ['TR','USA','EU']
normale=U
sens=len(sys.argv)>8
if sens:
    assert m=='USA'
    U=Path(sys.argv[8])
    G=['09B','14A']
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
def assembla(plans,who):
    return tuple(np.stack(v,axis=1)[np.arange(n),who[month]] for v in zip(*plans))
def diverso(plan,ref):
    idx,w,q=plan;x,y,z=ref
    return ((idx!=x)&((w>0)|(y>0))).any(1)|(w!=y).any(1)|(q!=z).any(1)
mods=[k+s for s in ('','_12','_reg') for k in 'RABVDX']+['Y','M','M0']
def vota(y,H,times):
    u=np.array([utilita(v,H,times) for v in y]).T
    r=np.array([np.diff(np.log(v[times])) for v in y]).T
    res=[];log=[];ww=[]
    for t,b in enumerate(times[:-1]):
        k=mature(t,times,b)
        w=np.zeros(82)
        if len(k):
            assert times[k[-1]+1]<=b-5
            w[k]=tempo(k)
        def scelta(x):
            if len(k)<12:return 0
            return np.flatnonzero(x>=x.max()-1.e-12)[0]
        a=w[k]@u[k];b0=w[k]@r[k]
        res.append((scelta(a),scelta(b0)));log.append(np.r_[len(k),times[k[-1]+1] if len(k) else -1,a,b0]);ww.append(w)
    return np.array(res),np.array(log),np.array(ww)
wk=pd.read_csv(normale/f'{m}_settimane.csv',usecols=['gruppo','h','rientro0','rientro1','indice0','indice1'])
aud=[];stima={};diffs=[]
new=list('RABVDXYMPSQTUELNO')+['P0','S0']
assert len(new)==len(set(new))==19
with ExitStack() as stack:
    def get(f,k):return stack.enter_context(np.load(f/f'{m}_{k}.npz'))
    zold=get(A,'piani');prevL=get(L,'nav');prevZ=get(A,'nav');pr=get(B,'piani');prevJ=get(B,'nav')
    for f in (prevL,prevZ,prevJ):np.testing.assert_array_equal(f['days'],days)
    for g in G:
        short,basew,mode,br,cp,shock=(d[g+'_'+k] for k in ['ids','w','mode','br','cap','shock'])
        baseids=np.r_[ix,nc,nc+1][short].astype(int)
        with np.load(P/f'work/W31/privato/distanze/{g}_I.npz') as z:base=z[m]
        dist=base if br.all() else np.where(br[:,None],base,.055)
        def leggi(ar,k):return tuple(ar[g+'_'+k+'_'+v] for v in ('ids','w','q'))
        J=leggi(pr,'J');gg=leggi(pr,'G');Z=leggi(zold,'Z')
        ids,w,q=J
        np.testing.assert_array_equal(w,basew)
        yh=prevL[key(g,'c1','H')];yi=prevL[key(g,'c1','I')]
        stored={'J':prevJ[key(g,'c1','J')],'G':prevJ[key(g,'c1','G')],'Z':prevZ[key(g,'c1','Z')]}
        if g=='FULL':
            for k,pl in [('J',J),('Z',Z),('G',gg)]:
                np.testing.assert_array_equal(run(g,'c1',k,pl),stored[k])
                stats.pop();orders.pop(key(g,'c1',k));nav.pop(key(g,'c1',k))
        with np.load(normale/f'{m}_{g}_fit.npz') as db:
            x={k:db[k] for k in ('t','h','ids','ends','coppie','via','score')}
            if sens:
                vv=db['voti'];ss=db['selezione'][:,1:]
                x['via']*=vv[np.arange(len(vv))[:,None],ss].min(2)>1.e-12
        plans={};timegate={}
        for name in list('RABVDXYMP')+['P0']:
            ixm=mods.index({'P':'M','P0':'M0'}.get(name,name));out=ids.copy()
            for r,(a,b) in enumerate(zip(x['h'],np.r_[x['h'][1:],n])):
                assert a==mo[x['t'][r]]+1
                if name in ('P','P0') and not x['via'][r,int(name=='P0')]:continue
                idx=slice(x['ends'][r],x['ends'][r+1]);v=np.full(nc+2,np.nan)
                v[x['ids'][idx]]=x['score'][idx,ixm]
                one=x['coppie'][r,ixm,0]
                t=np.arange(a,b)
                yes=(w[t].min(1)>0)&(w[t,1]<=w[t,0])&(ids[t]!=one).all(1)&(v[one]>v[ids[t,1]])
                out[t[yes],1]=one
            plans[name]=(out,w,q)
        d1=wk[wk.gruppo==g];h=d1.h.to_numpy()
        k0=np.searchsorted(h,mo[:-1],side='right')-1
        when=np.where(k0<0,-1,h[k0]);assert np.all(when<=mo[:-1])
        fields={}
        for j,(s0,qq,comb,pa) in enumerate([('S','Q','U','P'),('S0','T','E','P0')]):
            yes=(k0>=0)&d1['indice'+str(j)].to_numpy(bool)[k0]
            firm=np.array([b>=64 and yi[b-1]>yi[b-64] for b in mo[:-1]])
            mat=q.copy()
            add=yes&firm&(q[mo[:-1]].sum(1)==1)&(q[mo[:-1],1]<.75)
            mat[add[month]]+=np.array([-.25,.25])
            sig=np.zeros(n,bool);sig[h]=d1['rientro'+str(j)].to_numpy(bool)
            plans[s0]=(ids,w,mat);plans[qq]=(ids,w,rientro(q,sig))
            plans[comb]=(plans[pa][0],w,rientro(mat,sig))
            fields[s0]=add;fields[qq]=np.array([sum(sig[a:b]) for a,b in zip(mo,mo[1:])])
        for a in ['P','S','Q','U','P0','S0','T','E']:
            stored[a]=run(g,'c1',a,plans[a])
        allp=dict(plans,J=J,Z=Z,G=gg)
        for tag,names in [('plus',list('JZGPSQU')),('base',['J','Z','G','P0','S0','T','E'])]:
            y=[stored[k] for k in names];res,record,wt=vota(y,yh,mo)
            for t in (36,48,72):
                cut=mo[t];test=vota([v[:cut+1] for v in y],yh[:cut+1],mo[:t+1])
                for a,b in zip(test,(res,record,wt)):np.testing.assert_array_equal(a,b[:t])
            for name,val in zip(('scelte','voti','pesi'),(res,record,wt)):stima[g+'_'+tag+'_'+name]=val
            for j,name in enumerate(['L','N'] if tag=='plus' else ['O']):
                plans[name]=assembla([allp[k] for k in names],res[:,j])
                fields[name]=np.array(names)[res[:,j]]
        for t,b in enumerate(mo[:-1]):
            aud.append(dict(area=m,gruppo=g,t=t,giorno=str(days[b])[:10],settimana=when[t],n=int(record[t,0]),ultimo=int(record[t,1]),
                 **{k:v[t] for k,v in fields.items()}))
        for a,b in [('L',k) for k in ['J','G','N','O','U']]+[(k,'J') for k in 'RABVDXYMPSQTUE']+[('U','E'),('P','M'),('Q','T'),('S','S0')]:
            changes=diverso(plans[a],J if b=='J' else gg if b=='G' else plans[b])[:-1];jj=np.flatnonzero(changes)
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
assert len(stats)==len(nav)==len(orders)==(8 if sens else 128)*len(new)
write('esiti',stats);write('decisioni',aud);write('tagli',controlli);write('differenze',diffs)
for name,archive in [('pesi',stima),('piani',piani),('nav',dict(days=days,**nav)),('ordini',orders)]:
    np.savez_compressed(U/f'{m}_{name}.npz',**archive)
info('OK')
