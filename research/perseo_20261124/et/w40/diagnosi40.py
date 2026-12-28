"""Esame su traiettorie archiviate. Nessuna decisione del conto usa queste tabelle."""
from pathlib import Path
import numpy as np,pandas as pd
P=Path(__file__).resolve().parent
Q=P/'privato'
def load(s):return pd.read_csv(Q/(s+'.csv.gz'))
def save(s,x):x.to_csv(P/(s+'.csv'),index=False,float_format='%.11g')
def metric(v,d):
    g=100*np.expm1(np.log(v[...,-1]/v[...,0])*365.2425/(d[-1]-d[0]).days)
    dd=100*np.expm1((np.log(v)-np.maximum.accumulate(np.log(v),axis=-1)).min(-1))
    r=np.diff(v,axis=-1)/v[...,:-1]
    sor=r.mean(-1)*np.sqrt(252)/np.sqrt((np.minimum(0.,r)**2).mean(-1))
    return np.stack([g,dd,-g/dd,sor],axis=-1)
metrics=['CAGR','maxDD','Calmar','Sortino'];eps=1.e-9
def summary(z):
    h=z.drop(index='FULL');d=h[['Calmar','Sortino']].to_numpy()
    up=(d>eps).all(1);down=(d< -eps).all(1);eq=(np.abs(d)<=eps).all(1)
    return [*z.loc['FULL'],*h.median(),up.sum(),down.sum(),eq.sum(),30-up.sum()-down.sum()-eq.sum()]
cols=[*metrics,*['med_'+k for k in metrics],'entrambi','peggio','pari','discordi']
all0=load('universi').query("scenario=='cap_rit'");ext=load('universiB')
idx=['area','gruppo','metodo']
hashes=pd.concat([all0,ext[~ext.metodo.isin(['QUALITA','PRUDENTE','GREZZA'])]]).set_index(idx)
assert hashes.index.is_unique
con=load('conferme').set_index(idx);ev=load('eventi');om=load('omissioni')
assert len(con)==279 and len(ev)==con.segnali.sum()
assert np.array_equal(con.impronta,hashes.loc[con.index].impronta)
assert len(om)==con.xs('QUALITA',level='metodo').omissioni.sum()
c=hashes.loc[om.set_index(idx).index]
for k in metrics:np.testing.assert_allclose(om[k]+om['contributo_'+k],c[k].values,rtol=0,atol=2.e-8)
save('omissioni',om[om.gruppo=='FULL'])
r=om.groupby(['area','gruppo','livello'])
save('sensibilita',r[['vsRel_Calmar','vsRel_Sortino','vsBP_Calmar','vsBP_Sortino']].min().join(r.size().rename('prove')).reset_index())
print('Omissioni',len(om),'segnali',len(ev),'ripartenze verificate',con.replay.sum())
stat=[]
for (m,g,t,k),z in ev.groupby(idx+['azione']):
    u=z.query('maturo==1')
    stat.append([m,g,t,k,len(z),len(u),z.grezzo.eq(0).sum(),z.evitato.sum(),z.nuova.sum(),u.effetto.gt(0).sum(),u.effetto.lt(0).sum(),
        u.effetto.mean(),u.effetto.median(),u.spesa.mean(),u[u.evitato==1].effetto.mean(),u.soglia.mean()])
save('interventi',pd.DataFrame(stat,columns=idx+'azione segnali maturi da_zero evitati acquisti_alt positivi negativi beneficio_pb mediana_pb spese_pb beneficio_se_evitato soglia_media'.split()))
a=all0.set_index(idx);b=ext.set_index(idx)
grid=pd.read_csv(P/'configurazioni.csv').to_numpy()
quality=[];bands=[];orig=[];matches=[];matched=[]
for (m,g),x in ext.groupby(['area','gruppo']):
    with np.load(Q/f'pred_{g}_{m}.npz') as ar,np.load(Q/f'run_{g}_{m}.npz') as u,np.load(Q/f'ext_{g}_{m}.npz') as ex:
        days=pd.DatetimeIndex(u['dates']);mo=u['mo'];ix=u['ix']
        assert np.array_equal(ex['nomi'],x.metodo)
        np.testing.assert_allclose(metric(ex['v'],days),x[metrics],atol=2.e-8,rtol=0)
        np.testing.assert_equal(np.isin(ex['act'],[2,6]).sum(1),x.E.to_numpy())
        np.testing.assert_equal(np.isin(ex['act'],[4,8]).sum(1),x.L.to_numpy())
        for j,k in enumerate(['ZERO','PENDENZA','NEUTRA','QUALITA','PRUDENTE','GREZZA']):
            sel=np.flatnonzero((grid[:,4]==(0 if k=='GREZZA' else 1))&(grid[:,6]==(2 if k=='PRUDENTE' else 1)))
            np.testing.assert_equal(ex['pick'][j],sel[ex['score'][j].argmax(1)])
            if k in ['GREZZA','QUALITA','PRUDENTE']:np.testing.assert_equal(ex['score'][j],u['score'][:,sel])
        for i,k in enumerate(ex['nomi']):
            if k in ('QUALITA','GREZZA','PRUDENTE'):np.testing.assert_equal(ex['v'][i],u['v'][list(u['nomi']).index(k)])
        raw,adj,sd=ar['v'][4];n=ar['age'][4];y=ar['y'];ids=ar['ids']
        ix0=u['ix'];assert np.array_equal(ix,ar['ix'])
        valid=ar['app']&np.isfinite(y).all(2)&np.isfinite(raw).all(2)
        for label,sel in [('tutte',valid),('calibrate',valid&(n[:,None]>=13))]:
            i,c=np.where(sel);ww=1/sel.sum(1)[i];ww/=ww.sum()
            assert (ix[i]+8<=mo[-1]).all()
            for a0,y0,r0,f0 in [('E',y[i,c,1],raw[i,c,1],adj[i,c,1]),('L',y[i,c,0],raw[i,c,0],adj[i,c,0]),
                ('L-E',y[i,c,0]-y[i,c,1],raw[i,c,0]-raw[i,c,1],adj[i,c,0]-adj[i,c,1])]:
                def rm(h):return np.sqrt(ww@((y0-h)**2))
                quality.append([m,g,label,a0,len(i),sel.any(1).sum(),rm(r0),rm(f0),rm(0),ww@y0,ww@r0,ww@f0,ww@(y0>0)*100,
                    ww@np.maximum(5,sd[i,c,1]*.10),(f0>5).sum(),(f0>20).sum(),(f0>np.maximum(5,sd[i,c,1]*.10)).sum()])
                if g=='FULL' and label=='calibrate':
                    for model,v in [('grezza',r0),('corretta',f0)]:
                        for index,key in enumerate(['<=0','0-5','5-20','>20']):
                            mask=np.searchsorted([0,5,20],v)==index
                            if not mask.any():continue
                            weights=ww[mask]/ww[mask].sum()
                            bands.append([m,a0,model,key,mask.sum(),weights@v[mask],weights@y0[mask],100*(weights@(y0[mask]>0))])
        acts=u['azioni'];names=list(u['nomi'])
        for tag in ['SOLO_E','QUALITA','FISSA5','FISSA20','GREZZA','PRUDENTE','NEUTRA','ZERO','PENDENZA']:
            if tag in names:act=acts[names.index(tag)]
            else:act=ex['act'][list(ex['nomi']).index(tag)]
            ii=np.flatnonzero(act);cc=(act[ii].astype(int)-1)//4
            rr=raw[ii,cc,(act[ii]%4!=0).astype(int)]
            orig.append([m,g,tag,len(rr),int((rr==0).sum()),int((rr<0).sum()),int((rr>0).sum())])
            if tag in ['SOLO_E','QUALITA']:
                for i,c in zip(ii,cc):
                    matches.append([m,g,tag,ix[i],ids[i,c],ids[i,2],int(act[i]%4==0)])
        if g=='FULL':continue
        with np.load(Q/f'run_FULL_{m}.npz') as full:
            assert np.array_equal(full['dates'],u['dates'])
        if g.endswith('A'):
            with np.load(Q/f'run_{g[:2]}B_{m}.npz') as other:
                assert np.all(u['keep']^other['keep'])
save('affidabilita',pd.DataFrame(quality,columns='area gruppo campione confronto casi date RMSE_grezzo RMSE_corretto RMSE_zero esito grezzo corretto positivi_pct margine_media oltre5 oltre20 oltre_margine'.split()))
save('fasce',pd.DataFrame(bands,columns='area confronto metodo fascia casi stima esito positivi_pct'.split()))
save('origine',pd.DataFrame(orig,columns=idx+['segnali','zero','negativi','positivi']))
print('Conti B',len(ext))
pairs=[('ZERO','QUALITA'),('PENDENZA','QUALITA'),('NEUTRA','QUALITA'),('NEUTRA','PRUDENTE'),('PRUDENTE','QUALITA'),('ZERO','GREZZA'),('PENDENZA','GREZZA')]
comparison=[]
for m,x in ext.groupby('area'):
    z={k:v.set_index('gruppo')[metrics] for k,v in x.groupby('metodo')}
    z['RELATIVA']=a.xs((m,'RELATIVA'),level=['area','metodo'])[metrics]
    for suffix in ('','_R'):
        for method,ctrl in pairs:
            k=method+suffix;l=ctrl+suffix
            comparison.append([m,k,l,*summary(z[k]-z[l])])
        for method in ('NEUTRA','ZERO','PENDENZA'):
            k=method+suffix
            comparison.append([m,k,'RELATIVA',*summary(z[k]-z['RELATIVA'])])
save('panieriB',pd.DataFrame(comparison,columns=['area','metodo','base',*cols]))
# Decomposizione descrittiva con medie a pesi uguali sulle 30 restrizioni, delta sempre sul proprio RELATIVA.
h=pd.read_csv(P/'ampiezza.csv')
signals=pd.DataFrame(matches,columns=idx+['t','id','alternativo','cassa'])
matchrows=[];details=[];summaryrows=[]
for (m,tag),d in h.groupby(['area','metodo']):
    t=signals.query('area==@m and metodo==@tag')
    end=t[t.gruppo=='FULL']
    for g in sorted(d.gruppo.unique()):
        cut=t[t.gruppo==g]
        mm=[]
        for key in [['t'],['t','id'],['t','id','alternativo'],['t','id','alternativo','cassa']]:
            mm.append(len(end.merge(cut,on=key,validate='1:1')))
        matchrows.append([m,g,tag,len(end),len(cut),*mm])
        aa=a.loc[m,g,tag];rr=a.loc[m,g,'RELATIVA'];delta=aa[metrics]-rr[metrics]
        orig=d[d.gruppo==g].set_index('livello')
        full=a.loc[m,'FULL',tag][metrics]-a.loc[m,'FULL','RELATIVA'][metrics]
        np.testing.assert_allclose(orig.loc['intero',metrics].values.astype(float),full.values.astype(float),atol=1.e-8,rtol=0)
        for k in ['intero','vincolo','nuovo']:
            details.append([m,g,tag,k,orig.loc[k,'segnali'],*orig.loc[k,metrics]])
        details.append([m,g,tag,'meta',len(cut),*delta])
    assert d.query("livello=='intero'").disponibile.sum()==15*len(end)
save('abbinamenti',pd.DataFrame(matchrows,columns=idx+'catalogo meta data titolo coppia azione'.split()))
dt=pd.DataFrame(details,columns=idx+['livello','segnali',*metrics])
for key,z in dt.groupby(['area','metodo','livello']):
    d=z[['Calmar','Sortino']].to_numpy()
    summaryrows.append([*key,z.segnali.mean(),*z[metrics].mean(),*z[metrics].median(),int((d>eps).all(1).sum()),int((d< -eps).all(1).sum())])
save('decomposizione',pd.DataFrame(summaryrows,columns=['area','metodo','livello','segnali',*metrics,*['med_'+k for k in metrics],'migliori','peggiori']))
cdata=load('universiC');assert len(cdata)==2790
r0=[]
for (m,g),x in cdata.groupby(['area','gruppo']):
    with np.load(Q/f'run_{g}_{m}.npz') as ar,np.load(Q/f'delay_{g}_{m}.npz') as d:
        days=pd.DatetimeIndex(ar['dates']);z=ar['score'][:,:8]
        np.testing.assert_equal(d['even'],z[:,::2].argmax(1)*2)
        np.testing.assert_equal(d['odd'],1+z[:,1::2].argmax(1)*2)
        np.testing.assert_allclose(metric(d['v'],days),x[metrics],atol=2.e-8,rtol=0.)
for (m,sc),x in cdata.groupby(['area','scenario']):
    z={k:v.set_index('gruppo')[metrics] for k,v in x.groupby('metodo')}
    for k,l in [('GIORNO','RELATIVA'),('RIENTRO','GIORNO'),('TRASF','BASE_R'),('GIORNO_R','BASE_R'),('GIORNO_R','TRASF')]:
        r0.append([m,sc,k,l,*summary(z[k]-z[l])])
save('rientro',pd.DataFrame(r0,columns=['area','scenario','metodo','base',*cols]))
save('cataloghiC',cdata[cdata.gruppo=='FULL'].drop(columns=['impronta']))
print('Conti C',len(cdata))
