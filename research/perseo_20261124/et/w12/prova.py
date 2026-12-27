"""W12. Dalla radice di replica W10/W11. Selezione a espansione con scadenza anticipata."""
from pathlib import Path
import numpy as np,pandas as pd,sys
B=Path(__file__).resolve().parent
W=B.parent/'W10'
sys.path.insert(0,str(W))
import conto
scen={'base':{},'ritardo1':dict(lag=1),'ritardo2':dict(lag=2),'costi30':dict(bp=30),'stop50':dict(slip=50),'volume1':dict(volume=.01),'combinato':dict(volume=.01,lag=1,bp=30,slip=50)}
def draw(v):return (1-v/np.maximum.accumulate(v)).max()
def select(V,D,years):
    cost=np.maximum(0,np.log1p(-D[0])-np.log1p(-D))
    log=np.log(V/10000)
    for name,l in [('rigido',None),('libero',0),('meta',.5),('graduale',1),('doppio',2),('annuo',1)]:
        u=np.where(D<=D[0]+1e-12,log,-np.inf) if l is None else log/(years if name=='annuo' else 1)-l*cost
        i=np.flatnonzero(u>=u.max()-1.e-12)[0]
        yield name,i,cost[i],u[i]
def area(m):
    q=conto.carica(m);d=pd.DatetimeIndex(q['dates']);mo=np.flatnonzero(~d.to_period('M').duplicated())
    start,end=mo[48],mo[82];n=len(d);assert end==n-1
    yr=(d[end]-d[start]).days/365.2425
    with np.load(W/f'{m}_obiettivi.npz') as z:
        keys=[k[:-4] for k in z.files if k.endswith('_ids')]
        lib=[np.stack([z[k+'_'+field] for k in keys]) for field in ('ids','weights','mode','brake','cap','shock')]
    assert len(keys)==13 and keys[0]=='R10_UNICA'
    def run(idx,a,b,**kw):
        ids,w,mode,br,cap,shock=[x[idx,np.arange(n)] for x in lib]
        dist=q['dist'] if br.all() else (np.where(br[:,None],q['dist'],.055) if br.any() else .055)
        return conto.simula(m,ids,w,mode,dist,cap,a,b,shock=shock,**dict(dict(intere=1,slip=10),**kw))
    orig=pd.read_csv(W/f'{m}_interni.csv');sel=pd.read_csv(W/f'{m}_scelte.csv')
    fit=pd.read_csv(W/f'{m}_fit.csv')
    assert (fit.ultimo_target<fit.ultimo).all() and (fit.ultimo<fit.esecuzione).all() and fit.distanza.min()>=5
    for name in ['storico_fit','storico_s11']:
        f=pd.read_csv(B.parent/f'W09/{name}.csv')
        if name.endswith('s11'):assert len(f)==12 and (f.ultima<f.inizio).all()
        else:assert (f.last_target<f.month).all() and (f.last_admission<f.month).all()
    fixed=['R10_UNICA','H_UNICA','H_E0013','H_E0414','H_S11']
    plans={k:[keys.index(k)]*34 for k in fixed};log=[];scores=[]
    E={'H_E0414'};S={'H_S11'};F={k for k in keys if k.endswith('_E0414')}
    pools={tag:np.array([i for i,k in enumerate(keys) if k not in exclude]) for tag,exclude in
           dict(tutti=set(),noE=E,noS=S,noES=E|S,noFamE=F,noFamES=F|S).items()}
    assert list(map(len,pools.values()))==[13,12,12,11,9,8]
    bench=list(q['tickers']).index(q['bm'].item())
    phase=[]
    for h in mo[48:82]:
        x=q['C'][h-1]/q['C'][h-64]-1
        good=(q['low_observed'][h-1]&q['low_observed'][h-64]).astype(bool)&np.isfinite(x)
        good[-2:]=False
        assert good[bench] and good.sum()>0
        phase.append([m,str(d[h].to_period('M')),d[h-1],q['bm'].item(),x[bench],good.sum(),(x[good]>0).mean()])
    pd.DataFrame(phase,columns='area mese vigilia indice ret63 n ampiezza'.split()).to_csv(B/f'{m}_fasi.csv',index=False)
    A,C=[keys.index(k) for k in fixed[-2:]]
    eq=np.ones(n,bool)
    for x in lib:
        eq&=(x[A]==x[C]).reshape(n,-1).all(1)
    w1,w2=[lib[1][k] for k in (A,C)];i1,i2=[lib[0][k] for k in (A,C)]
    same=np.all((w1==w2)&((i1==i2)|(w1==0)),axis=1)
    pd.DataFrame({'data':d[start:end],'pesi_id':same[start:end],'completi':eq[start:end]}).to_csv(B/f'{m}_concordanza.csv',index=False)
    # Ogni saldo interno e calo viene ricalcolato fino alla scadenza, prima di selezionare.
    for j in range(48,82):
        cut=mo[j-1];dt=str(d[mo[j]].date());last=str(d[cut].date())
        f=orig[orig.mese==dt]
        assert list(f.strategia)==keys and (f.fino==last).all() and cut<mo[j]-5
        V=[];D=[]
        for i,k in enumerate(keys):
            v,orders,_=run(i,mo[27],cut)
            assert orders['day'].max()<cut
            V.append(v[-1]);D.append(draw(v))
        np.testing.assert_allclose(V,f.saldo,atol=1e-7,rtol=0)
        np.testing.assert_allclose(D,f.DD,atol=1e-12,rtol=0)
        for k,r,h in zip(keys,V,D):scores.append([m,dt,last,k,r,h,h<=D[0]+1e-12])
        for group,pool in pools.items():
            for tag,ix,cost,score in select(np.array(V)[pool],np.array(D)[pool],(d[cut]-d[mo[27]]).days/365.2425):
                if tag not in ('rigido','libero','graduale'):continue
                i=pool[ix]
                if tag=='rigido' and group=='tutti':assert keys[i]==sel[(sel.mese==dt)&(sel.selettore=='Esteso')].scelta.item()
                label=group+'_'+tag
                plans.setdefault(label,[]).append(i)
                log.append([m,dt,last,label,keys[i],V[i],D[i],D[0],cost,score])
    curves={};fills={};rows=[];records=[];volume=[]
    if m=='TR':
        with np.load(B.parent/'conto_TR/barre.npz') as t:vol=t['raw'][:,:,4]
    wnav=np.load(W/f'{m}_nav.npz');wf=np.load(W/f'{m}_ordini.npz')
    for model,plan in plans.items():
        assert len(plan)==34
        idx=np.array(plan)[np.clip(mo[48:].searchsorted(np.arange(n),'right')-1,0,33)]
        for scenario,kwargs in scen.items():
            nav,o,lim=run(idx,start,end,**kwargs)
            lab=model+'_'+scenario
            curves[lab]=nav;fills[lab]=o
            if model in fixed:
                np.testing.assert_array_equal(nav,wnav[lab]);np.testing.assert_array_equal(o,wf[lab])
            if model.startswith('tutti_'):
                old=lab.replace('tutti_', 'Esteso_')
                for kind,data in [('nav',nav),('ordini',o)]:
                    with np.load(B.parent/f'W11/{m}_{kind}.npz') as prev:np.testing.assert_array_equal(data,prev[old])
            if scenario=='base':
                for cut in mo[49:82]:
                    mod=idx.copy();mod[cut:]=(mod[cut:]+1)%13
                    v0,o0,_=run(mod,start,cut)
                    np.testing.assert_array_equal(nav[:len(v0)],v0)
                    np.testing.assert_array_equal(o[o['day']<cut],o0)
            rows.append([m,model,scenario,100*((nav[-1]/10000)**(1/yr)-1),100*draw(nav),nav[-1],len(o),o['stop'].sum(),o['fee'].sum(),lim,(np.diff(plan)!=0).sum(),yr])
            for month,r in zip(d[mo[48:82]],np.diff(np.log(nav[mo[48:]-start]))):
                records.append([m,model,scenario,str(month.to_period('M')),r])
            if m=='TR':
                agg=pd.DataFrame({'i':o['day'],'j':o['id'],'n':np.abs(o['qty'])}).groupby(['i','j']).n.sum().reset_index()
                a=vol[agg.i,agg.j];ratio=agg.n/np.where(a>0,a,np.nan)
                volume.append([model,scenario,len(a),ratio.isna().sum(),(ratio>.05).sum(),(ratio>1).sum(),ratio.max()*100])
    if volume:pd.DataFrame(volume,columns='modello scenario casi assenti oltre5 oltre100 max_pct'.split()).to_csv(B/'volumi.csv',index=False)
    for label,out in [('nav',curves),('ordini',fills)]:np.savez_compressed(B/f'{m}_{label}.npz',**out)
    print(m,len(rows),flush=True)
    return log,scores,rows,records
if __name__=='__main__':
    from multiprocessing import Pool
    with Pool(3) as p:out=p.map(area,['TR','USA','EU'])
    for batch,file,cols in zip(zip(*out),['scelte','interni','conti','mesi'],['area mese fino modello scelta saldo DD DD0 extra_log score','area mese fino scelta saldo DD ammessa','area modello scenario CAGR DD finale ordini stop costi limitati cambi anni','area modello scenario mese logret']):
        df=pd.DataFrame(sum(batch,[]),columns=cols.split())
        df.to_csv(B/(file+'.csv'),index=False)
        if file=='conti':print(df[df.scenario=='base'].round(3).to_string(index=False))
