"""Sintesi autonoma degli archivi privati posteriori alla simulazione."""
import pandas as pd,numpy as np
from pathlib import Path
P=Path(__file__).resolve().parent
Q=P/'privato'
def save(k,v):
    pd.DataFrame(v).to_csv(P/(k+'.csv'),index=False,float_format='%.10g')
def metric(v,d):
    y=(d[-1]-d[0]).days/365.2425
    rr=v[...,1:]/v[...,:-1]-1;dd=100*(v/np.maximum.accumulate(v,-1)-1.)
    cagr=100*((v[...,-1]/v[...,0])**(1/y)-1);loss=dd.min(-1)
    ds=np.minimum(0.,rr);risk=np.sqrt((ds*ds).mean(-1))
    return dict(CAGR=cagr,maxDD=loss,Calmar=cagr/np.maximum(1.e-10,-loss),Sortino=rr.mean(-1)*np.sqrt(252)/np.maximum(1.e-10,risk))
data=pd.read_csv(Q/'universi.csv.gz');assert len(data)==11067
ids=['area','gruppo','scenario']
keys=['CAGR','maxDD','Calmar','Sortino','esposto','ordini']
e=1.e-9
scenes=['positivo','ritardo','vol10','cap_rit','vol1']
names=data.query("area=='TR' and gruppo=='FULL' and scenario=='positivo'").metodo.tolist()
assert len(names)==23 and names[-2]=='INSIEME'
save('cataloghi',data[data.gruppo=='FULL'].drop(columns=['impronta','gruppo']))
lookup=data.set_index(ids+['metodo'])
tables=[];pairs=[]
for ctrl in ['BP','RELATIVA','PARI','PROPORZIONE','MEDIA_D','PURO','TEMPI','REL_R']:
    x=data.query("scenario in @scenes and metodo!=@ctrl").copy()
    if ctrl not in ['BP','RELATIVA']:
        x=x[x.scenario=='cap_rit']
    u=data.query("metodo==@ctrl").set_index(ids)
    delta=x.set_index(ids)[keys].to_numpy()-u.loc[x.set_index(ids).index,keys].to_numpy()
    x[keys]=delta;x['base']=ctrl
    x['migliorano']=(x.Calmar>e)&(x.Sortino>e)
    x['peggiorano']=(x.Calmar< -e)&(x.Sortino< -e)
    x['pari']=(x.Calmar.abs()<=e)&(x.Sortino.abs()<=e)
    group=x[x.gruppo!='FULL'].groupby(['area','scenario','metodo','base'])
    assert (group.size()==30).all()
    tables.append(group[keys].median().join(group[['migliorano','peggiorano','pari']].sum()).reset_index())
    pairs.append(x[x.gruppo=='FULL'][['area','scenario','metodo','base']+keys])
tab=pd.concat(tables);pair=pd.concat(pairs)
for region in ['TR','USA','EU']:
    save('panieri_'+region,tab[tab.area==region])
save('scarti',pair)
ci=pd.read_csv(P/'intervalli.csv')
for v in ci.query("mesi==6").itertuples():
    a=tab if v.ambito=='panieri' else pair
    n=a[(a.area==v.area)&(a.scenario=='cap_rit')&(a.metodo==v.metodo)&(a.base==v.base)]
    assert len(n)==1 and abs(n.iloc[0][v.metrica]-v.scarto)<1.e-8
out=[]
for k in names[1:]:
    x=pair.query("metodo==@k and base=='BP'");a=x[x.scenario=='cap_rit']
    z=tab.query("scenario=='cap_rit' and metodo==@k and base=='BP'")
    t=pair.query("metodo==@k and base=='RELATIVA' and scenario=='cap_rit'")
    out.append(dict(metodo=k,min_cataloghi=a.Calmar.min(),min_mediane=z.Calmar.min(),sortino=z.Sortino.min(),
        min_stress=x[x.scenario!='cap_rit'].groupby('scenario').Calmar.median().min(),min_su_RELATIVA=t.Calmar.min(),
        entrambi=z.migliorano.sum(),su_RELATIVA=tab.query("metodo==@k and base=='RELATIVA' and scenario=='cap_rit'").migliorano.sum() if k!='RELATIVA' else np.nan))
ver=pd.DataFrame(out)
ver['requisiti_BP']=(ver.min_cataloghi>e)&(ver.min_mediane>e)&(ver.sortino>=-e)&(ver.min_stress>e)
bounds=ci.query("mesi==6 and metrica=='Calmar'").groupby('metodo').sim_inf.min()
ver['limite_IC']=ver.metodo.map(bounds)
ver['conferma']=ver.requisiti_BP&(ver.min_su_RELATIVA>e)&(ver.limite_IC>0)
assert not ver.conferma.any()
save('verdetto',ver)
scores=[];learn=[];rows=[];periodi=[];rolling=[];diag=[];signals=[]
for (m,g),ref in data.query("scenario=='cap_rit'").groupby(['area','gruppo']):
    with np.load(Q/f'fit_{g}_{m}.npz') as ar:
        ev=ar['eval'];t=ar['log'];ix=ar['ix'];aux=ar['aux']
        assert np.min(t[:,0]-t[:,1])>=5
        assert np.all(t[t[:,4]<13,5:8]==1)
        for h,(i,j) in enumerate([(8,12),(12,15),(15,18)]):
            b=t[t[:,4]>=13]
            assert np.array_equal(b[:,5+h],b[:,i:j].argmin(1))
        learn.append([m,g,len(t),t[-1,2],t[-1,3],(t[:,4]>=13).sum(),min(t[:,0]-t[:,1]),t[-1,-2],t[-1,-1],
                      *(np.bincount(t[:,5].astype(int),minlength=4)),*(np.bincount(t[:,6].astype(int),minlength=3)),*(np.bincount(t[:,7].astype(int),minlength=3))])
        for h in [2,5,10,21]:
            v=ev[ev[:,1]==h];mm=np.nanmean(v,0)
            scores.append([m,g,h,len(v),v[:,2].sum(),v[:,3].sum(),*mm[4:]])
    with np.load(Q/f'run_{g}_{m}.npz') as ar:
        mo=ar['mo'];d=pd.DatetimeIndex(ar['dates']);w=ar['pesi'];ac=ar['azioni'];marg=ar['marginale']
        assert np.allclose(w[-2].sum(1),w[-1].sum(1),rtol=0,atol=1.e-12)
        assert np.allclose(w[-5].sum(1),w[-4].sum(1),rtol=0,atol=1.e-12)
        v=ar['v3'][ar['r3']]
        for fld,r in metric(v,d).items():np.testing.assert_allclose(r,ref.set_index('metodo').loc[names,fld],atol=1.e-9)
        for j,k in enumerate(names[4:]):
            dif=w[j+4]!=w[2];act=ac[j]
            signals.append([m,g,k,int((w[2,ix]>0).sum()),*np.bincount(act.ravel(),minlength=7)[1:],dif.any(1).sum(),dif.sum()])
        for name,a,b in [('2020-23',0,48),('2024-26',48,82),('senza26',0,72)]+[(str(2020+i),12*i,min(82,12*i+12)) for i in range(7)]:
            if g!='FULL' and name not in ['2020-23','2024-26','senza26']:continue
            u=slice(mo[a],mo[b]+1);r=metric(v[:,u],d[u])
            for i,k in enumerate(names):
                periodi.append([m,g,k,name,*[r[f][i] for f in keys[:4]],100*(v[i,mo[b]]/v[i,mo[a]]-1)])
        c=np.stack([np.stack(list(metric(v[:,mo[i]:mo[i+36]+1],d[mo[i]:mo[i+36]+1]).values()),1) for i in range(47)])
        for parent in ['BP','RELATIVA']:
            dt=c-c[:,[names.index(parent)]]
            for i,k in enumerate(names):
                rolling.append([m,g,k,parent,*np.median(dt[:,i],0),np.all(dt[:,i,2:]>e,1).sum()])
    if g=='FULL':
        for s in ['cap_rit','positivo']:
            with np.load(Q/f'run_{g}_{m}.npz') as ar:
                j=str(scenes.index(s));v=ar['v'+j][ar['r'+j]]
                for i,k in enumerate(names):
                    j0=np.argmin(v[i]/np.maximum.accumulate(v[i]));p0=np.argmax(v[i,:j0+1])
                    ret=np.flatnonzero(v[i,j0:]>=v[i,p0])
                    diag.append([m,s,k,str(d[p0].date()),str(d[j0].date()),str(d[j0+ret[0]].date()) if len(ret) else '',100*(v[i,j0]/v[i,p0]-1)])
qual=pd.DataFrame(scores,columns='area gruppo h settimane osservazioni deboli'.split()+[f'{a}_{b}' for a in ('mse','mae','brier') for b in ('ridge','rete','media_storica','rete_intera','mix')]+'pin pin0 copertura sotto sopra'.split())
for r in ['TR','USA','EU']:save('qualita_'+r,qual[qual.area==r])
save('stime',pd.DataFrame(learn,columns='area gruppo mesi settimane esempi selezioni gap mse_inizio mse_fine r01 r1 r10 r_media n_media n_meta n_tutta q_media q_meta q_tutta'.split()))
save('episodi',pd.DataFrame(diag,columns='area scenario metodo picco fondo ritorno maxDD'.split()))
sig=pd.DataFrame(signals,columns='area gruppo metodo attive meta esci aspetta rientra cambia altro giorni quote_giorno'.split())
save('interventi',sig)
per=pd.DataFrame(periodi,columns='area gruppo metodo periodo CAGR maxDD Calmar Sortino rendimento'.split())
roll=pd.DataFrame(rolling,columns='area gruppo metodo base CAGR maxDD Calmar Sortino entrambi'.split())
save('periodi',per[per.gruppo=='FULL']);save('mobili',roll[roll.gruppo=='FULL'])
for f,t in [('periodi',per),('mobili',roll)]:t.to_csv(Q/(f+'.csv.gz'),compression=dict(method='gzip',mtime=0),index=False)
print('cataloghi e scarti verificati',len(data))
