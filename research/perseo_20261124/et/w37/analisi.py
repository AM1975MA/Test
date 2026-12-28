"""Sintesi dal solo archivio W37. Ricalcola survey, confronti, finestre e verdetto."""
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
a=load('universi');b=load('universiB')
assert len(a)==93*75 and len(b)==93*21
meas=['CAGR','maxDD','Calmar','Sortino']
eps=1.e-9
ix=['area','gruppo','scenario','metodo']
frame=pd.concat([a,b])
assert not frame.duplicated(ix).any()
allmetrics=frame.set_index(ix)
hashes=pd.read_csv(Q/'controllo_omissioni.csv').set_index(['area','gruppo'])
cfg=pd.read_csv(P/'configurazioni.csv').to_numpy()
cfgB=pd.read_csv(P/'configurazioniB.csv').to_numpy()
cases=load('previsioni')
horizon=[];roll=[];periods=[];freq=[];pack=[];n=fills=0
for (m,g),x in a.groupby(['area','gruppo']):
    raw=x[x.scenario=='cap_rit']
    with np.load(Q/f'run_{g}_{m}.npz') as ar,np.load(Q/f'prot_{g}_{m}.npz') as pr,np.load(Q/f'effetti_{g}_{m}.npz') as original,np.load(Q/f'prev_{g}_{m}.npz') as pre:
        mo=ar['mo'];days=pd.DatetimeIndex(ar['dates']);end=mo[-1]
        assert len(mo)==83 and days[0]==pd.Timestamp('2020-01-02') and days[-1]==pd.Timestamp('2026-11-02') and days[mo[25]]==pd.Timestamp('2022-02-01')
        assert (pre['log'][:,0]-pre['log'][:,1]>=5).all() and (pr['log'][:,3]-pr['log'][:,4]>=5).all()
        assert np.array_equal(ar['ix'],pre['ix']) and np.array_equal(original['ix'],pre['ix'])
        assert np.all(original['base'][:,0]==10000.)
        for k,r in zip(['positivo','ritardo','vol10','vol1'],[0,1,2,4]):
            check=x[x.scenario==k]
            np.testing.assert_allclose(metric(ar['v'+str(r)],days),check[meas],atol=2e-8,rtol=0)
            n+=len(check)
        tt=ar['nomi'].tolist()+pr['nomi'].tolist();allv=np.vstack([ar['v'],pr['v']])
        assert (allv[:,0]==10000.).all() and (allv>0).all()
        comp=pd.concat([raw,b[(b.area==m)&(b.gruppo==g)]])
        assert tt==comp.metodo.tolist()
        np.testing.assert_allclose(metric(allv,days),comp[meas],rtol=0,atol=2.e-8)
        n+=len(tt)
        ff=ar['ordini'];lim=ar['lim']
        for j,r in enumerate(raw.itertuples()):
            if lim[j+1]>lim[j]:
                f=ff[lim[j]:lim[j+1]]
                assert hashlib.sha256(allv[j].tobytes()+f.tobytes()).hexdigest()==r.impronta and len(f)==r.ordini
                fills+=1
                if r.metodo=='DIRETTA':assert r.impronta==hashes.loc[m,g].impronta
        for arr,grid,lab in [(ar,cfg,'LIBERA'),(pr,cfgB,'LIBERA_B')]:
            scores=arr['score'];picks=arr['scelte'];last=arr['last']
            assert np.isfinite(scores).all() and np.array_equal(scores.argmax(1),picks[0])
            assert (scores[:25]==0.).all() and np.array_equal(last[25:],mo[24:-2]) and (mo[25:-1]-last[25:]>=18).all()
            assert np.all(last[:25]==-1)
            key=arr['nomi'].tolist();key=key[key.index(lab):]
            assert len(key)==len(picks)
            for i,tag in enumerate(key):
                if not tag.endswith('_T'):continue
                prefix=tag[:-2];j=key.index(prefix+'_1');k=key.index(prefix+'_0')
                idx=picks[i,25:];tgt=picks[j,25:];ref=picks[k,25:]
                assert np.all((grid[idx]!=grid[ref]).any(1))
                freq.append([m,g,prefix,int((idx!=tgt).sum()),int((tgt[1:]!=tgt[:-1]).sum())])
        assert np.array_equal(allv[tt.index('CINQUE_PB')],allv[tt.index('N_MSE_5')])
        active=ar['segnali'];idx=ar['ix']
        fi=tt.index('DIRETTA');sy=active[fi]>0
        assert np.array_equal(sy,pre['prev'][8,:,:,2,1]>pre['bar'][8,:,2,None])
        np.testing.assert_equal(pr['flags'][8,0,0,1],pre['prev'][8,:,:,2,1]>pre['bar'][8,:,1,None])
        for k in ['QUARTO','TUTTO','MISURA']:assert np.array_equal(sy,active[tt.index(k)]>0)
        valid=sy&np.isfinite(original['y'][8,:,:,1])
        row=cases[(cases.area==m)&(cases.gruppo==g)&(cases.stimatore=='DIRETTA')&(cases.soglia=='dinamica')].iloc[0]
        assert valid.sum()==row.tagli
        horizon.append([m,g,int(sy.sum()),int(valid.sum()),int(row.favorevoli),int(row.dannosi),int((sy.any(1)).sum()),int(np.array_equal(allv[fi],allv[tt.index('RELATIVA')]))])
        chosen=['BP','RELATIVA','REL_RINVIO','DIRETTA','FISSA100','RINVIO','RISTIMA_RINVIO','LIBERA','N_ECON_D','U_MSE_D','U_ECON_D','LIBERA_B']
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
if (P.parent/'W36/privato/universi.csv.gz').is_file():
    older=pd.read_csv(P.parent/'W36/privato/universi.csv.gz').set_index(ix)
    ctrl=a[a.metodo.isin(['BP','TEMPI','RELATIVA','REL_RINVIO'])].copy()
    rev=ctrl.metodo=='REL_RINVIO'
    ctrl.loc[rev,'scenario']='rinvio'
    ctrl.loc[rev,'metodo']='RELATIVA'
    cc=ctrl.set_index(ix)
    np.testing.assert_equal(cc.impronta.values,older.loc[cc.index].impronta.values)
    print('Impronte W36 riscontrate',len(cc))
print('Conti ricalcolati',n,'impronte di saldi e ordini',fills,flush=True)
save('attivazioni',pd.DataFrame(horizon,columns='area gruppo segnali maturi positivi negativi revisioni pari_RELATIVA'.split()))
save('scelte',pd.DataFrame(freq,columns='area gruppo domanda mesi_diversi cambi_piano'.split()))
save('periodi',pd.DataFrame(periods,columns=['area','metodo','periodo',*meas]))
mob=pd.DataFrame(roll,columns=['area','gruppo','metodo','base','finestre','entrambi','peggio',*meas])
save('mobili',mob[mob.gruppo=='FULL'])
data=pd.DataFrame(pack,columns=['area','gruppo','periodo','metodo',*meas])
data.to_csv(Q/'periodi.csv.gz',index=False,compression=dict(method='gzip',mtime=0))
main=data.query('periodo=="intero"')
fiss=[('previsione','CINQUE_PB','TEORIA_5'),('selezione','CINQUE_PB','FISSA100_5'),('attivazione','DIRETTA','RELATIVA'),
      ('margine','CINQUE_PB','ZERO_PB'),('dinamica','DIRETTA','CINQUE_PB'),('quarto','QUARTO','DIRETTA'),('tutto','TUTTO','DIRETTA'),
      ('misura','MISURA','DIRETTA'),('rinvio','REL_RINVIO','RELATIVA'),('rinvio_attivo','RISTIMA_RINVIO','DIRETTA'),('stop','STRETTO','DIRETTA'),
      ('tempi','DIRETTA_TEMPI','DIRETTA_BP'),('relativa','DIRETTA','DIRETTA_TEMPI'),
      ('minimo','U_MSE_D','N_MSE_D'),('minimo_econ','U_ECON_D','N_ECON_D'),('valore','N_ECON_D','N_MSE_D'),('valore_minimo','U_ECON_D','U_MSE_D')]
pairs=[]
for topic,met,ref in fiss:
    pairs.extend([(topic,'fisso',met,ref),(topic,'trasferito',topic+'_T',topic+'_0'),(topic,'riesame',topic+'_1',topic+'_0'),(topic,'solo_riesame',topic+'_1',topic+'_T')])
for met in data.metodo.drop_duplicates():
    if met.endswith(('_1','_0','_T')):continue
    for ref in ['BP','RELATIVA']:
        if met!=ref:pairs.append(('riferimento','fisso',met,ref))
pairs.extend([('invio','stesse_istruzioni','RINVIO','DIRETTA'),('invio','nuova_stima','RISTIMA_RINVIO','RINVIO'),('invio','effetto_netto','RISTIMA_RINVIO','REL_RINVIO'),
              ('riserva','comune','N_MSE_D','DIRETTA'),('riferimento','fisso','DIRETTA','TEORIA')])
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
    for ref in ['BP','RELATIVA','TEORIA']:stress.append([m,sc,ref,*summary(z['DIRETTA']-z[ref])])
st=pd.DataFrame(stress,columns=['area','scenario','base',*cols]);save('stress',st)
ci=pd.read_csv(P/'intervalli.csv')
for v in ci.query("mesi==6").itertuples():
    row=st[(st.area==v.area)&(st.scenario=='cap_rit')&(st.base==v.base)].iloc[0]
    assert abs(row[('med_' if v.ambito=='panieri' else '')+v.metrica]-v.scarto)<2e-8
bb=st.query('base=="BP"');x=bb.query('scenario=="cap_rit"');z=st.query('base=="RELATIVA" and scenario=="cap_rit"')
items={'min_calmar_cataloghi_BP':x.Calmar.min(),'min_mediana_calmar_BP':x.med_Calmar.min(),'min_mediana_sortino_BP':x.med_Sortino.min(),
       'min_stress_mediano':bb.query('scenario!="cap_rit"').groupby('scenario').Calmar.median().min(),'min_calmar_RELATIVA':z.Calmar.min(),
       'min_IC95_calmar':ci.query('mesi==6 and metrica=="Calmar"').sim_inf.min()}
save('verdetto',pd.DataFrame([[k,v,v>=-eps if 'sortino' in k else v>eps] for k,v in items.items()],columns=['controllo','misura','superato']))
for suff,key in [('', 'DIRETTA'),('B','U_MSE_D')]:
    check=pd.read_csv(Q/f'controllo_omissioni{suff}.csv').set_index(['area','gruppo'])
    events=load(f'omissioni{suff}')
    ref=allmetrics.xs(('cap_rit',key),level=['scenario','metodo'])
    assert len(check)==93 and np.array_equal(check.impronta,ref.loc[check.index].impronta)
    t=ref.loc[pd.MultiIndex.from_frame(events[['area','gruppo']])]
    for k in meas:
        np.testing.assert_allclose(events[k]+events['contributo_'+k],t[k].to_numpy(),rtol=0,atol=2.e-8)
    print(key,len(events),'esclusioni verificate,',check.replay.sum(),'ricalcoli')
