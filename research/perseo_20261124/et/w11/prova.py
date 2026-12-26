"""Eseguire dalla radice di replica con W10 disponibile."""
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
        dist=np.where(br[:,None],q['dist'],.055) if br.any() else .055
        return conto.simula(m,ids,w,mode,dist,cap,a,b,shock=shock,**dict(dict(intere=1,slip=10),**kw))
    orig=pd.read_csv(W/f'{m}_interni.csv');sel=pd.read_csv(W/f'{m}_scelte.csv')
    plans={'Ridge':[0]*34};log=[];scores=[]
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
        for group,size in [('Locale',9),('Esteso',13)]:
            for tag,i,cost,score in select(np.array(V[:size]),np.array(D[:size]),(d[cut]-d[mo[27]]).days/365.2425):
                if tag=='rigido':assert keys[i]==sel[(sel.mese==dt)&(sel.selettore==group)].scelta.item()
                label=group+'_'+tag
                plans.setdefault(label,[]).append(i)
                log.append([m,dt,last,label,keys[i],V[i],D[i],D[0],cost,score])
    if m=='TR':
        within=(d[mo[48:82]]>='2025-06-01')&(d[mo[48:82]]<'2026-08-01')
        assert within.sum()==14
        for tag,test in [('solo14',within),('fuori14',~within)]:
            plans[tag]=np.where(test,plans['Esteso_graduale'],plans['Esteso_rigido'])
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
            if model in ['Ridge','Esteso_rigido','Locale_rigido']:
                old=('R10_UNICA' if model=='Ridge' else model.split('_')[0])+'_'+scenario
                np.testing.assert_array_equal(nav,wnav[old]);np.testing.assert_array_equal(o,wf[old])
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
    out=[area(m) for m in ['TR','USA','EU']]
    for batch,file,cols in zip(zip(*out),['scelte','interni','conti','mesi'],['area mese fino modello scelta saldo DD DD0 extra_log score','area mese fino scelta saldo DD ammessa','area modello scenario CAGR DD finale ordini stop costi limitati cambi anni','area modello scenario mese logret']):
        df=pd.DataFrame(sum(batch,[]),columns=cols.split())
        df.to_csv(B/(file+'.csv'),index=False)
        if file=='conti':print(df[df.scenario=='base'].round(3).to_string(index=False))
