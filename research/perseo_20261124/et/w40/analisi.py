"""Sintesi W40 dai soli percorsi salvati, con ricalcolo indipendente e confronto appaiato."""
from pathlib import Path
import numpy as np,pandas as pd,hashlib
P=Path(__file__).resolve().parent
Q=P/'privato'
def save(k,v):pd.DataFrame(v).to_csv(P/(k+'.csv'),index=False,float_format='%.11g')
def load(q):return pd.read_csv(Q/(q+'.csv.gz'))
def metric(v,d):
    g=100*np.expm1(np.log(v[...,-1]/v[...,0])*365.2425/(d[-1]-d[0]).days)
    dd=100*np.expm1((np.log(v)-np.maximum.accumulate(np.log(v),axis=-1)).min(-1))
    r=np.diff(v,axis=-1)/v[...,:-1]
    sor=r.mean(-1)*np.sqrt(252)/np.sqrt((np.minimum(0.,r)**2).mean(-1))
    return np.stack([g,dd,-g/dd,sor],axis=-1)
a=load('universi')
assert len(a)==93*93
meas=['CAGR','maxDD','Calmar','Sortino']
eps=1.e-9
ix=['area','gruppo','scenario','metodo']
frame=a
assert not frame.duplicated(ix).any()
allmetrics=frame.set_index(ix)
cfg=pd.read_csv(P/'configurazioni.csv').to_numpy()
horizon=[];roll=[];periods=[];freq=[];pack=[];n=fills=0
for (m,g),x in a.groupby(['area','gruppo']):
    raw=x[x.scenario=='cap_rit']

    with np.load(Q/f'run_{g}_{m}.npz') as ar,np.load(Q/f'pred_{g}_{m}.npz') as pre:
        mo=ar['mo'];days=pd.DatetimeIndex(ar['dates']);end=mo[-1]
        assert len(mo)==83 and days[0]==pd.Timestamp('2020-01-02') and days[-1]==pd.Timestamp('2026-11-02') and days[mo[25]]==pd.Timestamp('2022-02-01')

        assert (pre['fit'][:,1]-pre['fit'][:,2]>=5).all()
        assert np.array_equal(ar['ix'],pre['ix'])
        for k,r in zip(['positivo','ritardo','vol10','vol1'],[0,1,2,4]):
            check=x[x.scenario==k]
            np.testing.assert_allclose(metric(ar['v'+str(r)],days),check[meas],atol=2e-8,rtol=0)
            n+=len(check)

        tt=ar['nomi'].tolist();allv=ar['v']
        assert (allv[:,0]==10000.).all() and (allv>0).all()
        comp=raw
        assert tt==comp.metodo.tolist()
        np.testing.assert_allclose(metric(allv,days),comp[meas],rtol=0,atol=2.e-8)
        n+=len(tt)
        ff=ar['ordini'];lim=ar['lim']
        for j,r in enumerate(raw.itertuples()):
            if lim[j+1]>lim[j]:
                f=ff[lim[j]:lim[j+1]]
                assert hashlib.sha256(allv[j].tobytes()+f.tobytes()).hexdigest()==r.impronta and len(f)==r.ordini
                fills+=1
        for arr,grid,lab in [(ar,cfg,'LIBERA')]:
            scores=arr['score'];picks=arr['scelte'];last=arr['last']
            assert np.isfinite(scores).all() and np.array_equal(scores[:,:-1].argmax(1),picks[0])
            assert (scores[:25]==0.).all() and np.array_equal(last[25:],mo[24:-2]) and (mo[25:-1]-last[25:]>=18).all()
            assert np.all(last[:25]==-1)
            key=arr['nomi'].tolist();key=key[key.index(lab):]
            assert len(key)==len(picks)
            for i,tag in enumerate(key):
                if not tag.endswith('_T'):continue
                prefix=tag[:-2];j=key.index(prefix+'_1');k=key.index(prefix+'_0')
                idx=picks[i,25:];tgt=picks[j,25:];ref=picks[k,25:]
                if prefix in ['attiva','soloE','soloL']:
                    np.testing.assert_equal(grid[idx,:3],grid[ref,:3])
                    assert (grid[ref,-1]==-1).all() and (grid[idx,4]==1).all() and (grid[idx,5]==0).all()
                else:assert np.all((grid[idx]!=grid[ref]).sum(1)==1)
                freq.append([m,g,prefix,int((idx!=tgt).sum()),int((tgt[1:]!=tgt[:-1]).sum())])



        assert (pre['cal'][:,1]-pre['cal'][:,2]>=5).all()
        assert (pre['fit'][:,3]>=26).all() and (pre['cal'][:,3]>=13).all()
        sy=ar['azioni'];bits=ar['stati'];idx=ar['ix'];tgt=pre['ids'][:,:2]
        assert ar['keep'][ff['id']].all()
        for j,tag in enumerate(tt):
            orders=ff[lim[j]:lim[j+1]]
            unique,rev=np.unique(orders['id'],return_inverse=True)
            pos=np.zeros((len(idx)+1,len(unique)),int)
            np.add.at(pos,(idx.searchsorted(orders['day'],side='right'),rev),orders['qty'].astype(int))
            state=np.array([(pos.cumsum(0)[:-1]*(tgt[:,h,None]==unique[None])).sum(1)>0 for h in range(2)]).T
            np.testing.assert_equal(state[:,0].astype(int)+2*state[:,1],bits[j])

            i=np.flatnonzero(sy[j]);c=(sy[j,i].astype(int)-1)//4
            assert not state[i,c].any()
        assert np.all(np.isin(sy,[0,2,4,6,8]))
        raw,adj,sd=pre['v'][4]
        for tag in ['QUALITA','PRUDENTE','GREZZA','SOLO_E','NUOVI','FISSA5','FISSA20']:
            j=tt.index(tag)
            x=raw if tag in ('GREZZA','SOLO_E','NUOVI') else adj
            L=x[:,:,0];E=x[:,:,1]
            H=5 if tag in ('SOLO_E','NUOVI','FISSA5') else 20 if tag=='FISSA20' else np.maximum(.10*sd[:,:,1],5)
            valid=np.column_stack(((bits[j]&1)==0,(bits[j]&2)==0))
            cash=np.minimum(L,L-E)
            if tag=='PRUDENTE':allow=(cash>=-H)|(E>H)
            elif tag=='SOLO_E':allow=E>H
            elif tag=='NUOVI':allow=np.maximum(L,E)>H
            else:allow=(cash>H)|(E>H)
            np.testing.assert_equal(sy[j]>0,(allow&valid).any(1))
        chosen=['BP','RELATIVA','SOLO_E','NUOVI','QUALITA','PRUDENTE','LIBERA','GREZZA','attiva_1','attiva_0','RIENTRO','FISSA5','FISSA20','SENZA_L']
        vv=allv[[tt.index(k) for k in chosen]]
        rolling=np.stack([metric(vv[:,i:j+1],days[i:j+1]) for i,j in zip(mo,mo[36:])])
        for i,k in enumerate(chosen):
            for ctrl in ['BP','RELATIVA']:
                if ctrl==k:continue
                delta=rolling[:,i]-rolling[:,chosen.index(ctrl)]
                roll.append([m,g,k,ctrl,len(delta),int(((delta[:,-2:]>eps).all(1)).sum()),int(((delta[:,-2:]< -eps).all(1)).sum()),*np.median(delta,axis=0)])
        for label,l,r in [('intero',0,82),('dopo25',25,82),('inizio',0,48),('recente',48,82)]+[(str(year),12*(year-2020),min(82,12*(year-2019))) for year in range(2020,2027)]:
            if label not in ('intero','dopo25') and g!='FULL':continue
            val=metric(allv[:,mo[l]:mo[r]+1],days[mo[l]:mo[r]+1])
            for i,k in enumerate(tt):
                if label in ('intero','dopo25'):pack.append([m,g,label,k,*val[i]])
                if g=='FULL' and k in chosen:periods.append([m,k,label,*val[i]])


print('Conti ricalcolati',n,'impronte di saldi e ordini',fills,flush=True)
save('scelte',pd.DataFrame(freq,columns='area gruppo domanda mesi_diversi cambi_piano'.split()))
save('periodi',pd.DataFrame(periods,columns=['area','metodo','periodo',*meas]))
mob=pd.DataFrame(roll,columns=['area','gruppo','metodo','base','finestre','entrambi','peggio',*meas])
save('mobili',mob[mob.gruppo=='FULL'])
data=pd.DataFrame(pack,columns=['area','gruppo','periodo','metodo',*meas])
data.to_csv(Q/'periodi.csv.gz',index=False,compression=dict(method='gzip',mtime=0))
main=data.query('periodo=="intero"')


confronti={'attiva':('QUALITA','RELATIVA'),'calibra':('QUALITA','GREZZA'),'soglia20':('FISSA20','FISSA5'),
 'errore':('QUALITA','FISSA5'),'errore20':('QUALITA','FISSA20'),'attesa':('QUALITA','SENZA_L'),'prudenza':('PRUDENTE','QUALITA'),
 'ingresso':('QUALITA','SOLO_L'),'rango':('RANGO','QUALITA'),'esposizione':('QUALITA','BASE_BP'),
 'stop':('STRETTO','QUALITA'),'rientro':('RIENTRO','QUALITA'),'soloE':('SENZA_L','RELATIVA'),'soloL':('SOLO_L','RELATIVA')}

fiss=[(k,*v) for k,v in confronti.items()]
pairs=[]
for topic,met,ref in fiss:
    pairs.extend([(topic,'fisso',met,ref),(topic,'trasferito',topic+'_T',topic+'_0'),(topic,'riesame',topic+'_1',topic+'_0'),(topic,'solo_riesame',topic+'_1',topic+'_T')])
for met in data.metodo.drop_duplicates():
    if met.endswith(('_1','_0','_T')):continue
    for ref in ['BP','RELATIVA']:
        if met!=ref:pairs.append(('riferimento','fisso',met,ref))


for ref in ['SOLO_E','NUOVI','GREZZA']:
    pairs.append(('riferimento','fisso','QUALITA',ref))
def summary(z):
    h=z.drop(index='FULL');d=h[['Calmar','Sortino']].to_numpy()
    up=(d>eps).all(1);down=(d< -eps).all(1);eq=(np.abs(d)<=eps).all(1)
    return [*z.loc['FULL'],*h.median(),up.sum(),down.sum(),eq.sum(),30-up.sum()-down.sum()-eq.sum()]
summaryrows=[]
for (m,period),x in data.groupby(['area','periodo']):
    z={k:g.set_index('gruppo')[meas] for k,g in x.groupby('metodo')}
    for topic,label,met,ref in pairs:
        summaryrows.append([m,period,topic,label,met,ref,*summary(z[met]-z[ref])])
cols=[*meas,*['med_'+k for k in meas],'entrambi','peggio','pari','discordi']
res=pd.DataFrame(summaryrows,columns=['area','periodo','domanda','confronto','metodo','base',*cols])
for period,piece in res.groupby('periodo'):save('panieri_'+period,piece)
stress=[]
for (m,sc),x in a.groupby(['area','scenario']):
    z={k:g.set_index('gruppo')[meas] for k,g in x.groupby('metodo')}
    for ref in ['BP','RELATIVA','SOLO_E']:stress.append([m,sc,ref,*summary(z['QUALITA']-z[ref])])
st=pd.DataFrame(stress,columns=['area','scenario','base',*cols]);save('stress',st)
ci=pd.read_csv(P/'intervalli.csv')
for v in ci.query("mesi==6").itertuples():
    row=st[(st.area==v.area)&(st.scenario=='cap_rit')&(st.base==v.base)].iloc[0]
    assert abs(row[('med_' if v.ambito=='panieri' else '')+v.metrica]-v.scarto)<2e-8
bb=st.query('base=="BP"');x=bb.query('scenario=="cap_rit"');z=st.query('base=="RELATIVA" and scenario=="cap_rit"')
items={'min_calmar_cataloghi_BP':x.Calmar.min(),'min_mediana_calmar_BP':x.med_Calmar.min(),'min_mediana_sortino_BP':x.med_Sortino.min(),
       'min_stress_mediano':bb.query('scenario!="cap_rit"').groupby('scenario').Calmar.median().min(),'min_calmar_RELATIVA':z.Calmar.min(),
       'min_calmar_SOLO_E':st.query('base=="SOLO_E" and scenario=="cap_rit"').Calmar.min(),'min_IC95_calmar':ci.query('mesi==6 and metrica=="Calmar"').sim_inf.min()}
save('verdetto',pd.DataFrame([[k,v,v>=-eps if 'sortino' in k else v>eps] for k,v in items.items()],columns=['controllo','misura','superato']))

