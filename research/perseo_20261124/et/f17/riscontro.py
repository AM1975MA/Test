"""Riscontro economico dei due blocchi e rendimenti dei 13 forti."""
import sys
import pandas as pd,numpy as np
from pathlib import Path
from criteri import G,S
from contextlib import ExitStack
assert __debug__
W,U,O=map(Path,sys.argv[1:])
def write(f,df):pd.DataFrame(df).to_csv(O/(f+'.csv'),index=False,float_format='%.11g')
def data(folder,f):return pd.read_csv(folder/'risultati'/(f+'.csv'))
q=O/'tranche'
out=[];target=[];combined=[];acquisti=[];annuali=[]
for fol,name in [(O,'principale'),(q,'tranche')]:
    quad=data(fol,'quadro')
    combined.append(quad.assign(blocco=name))
    ann=data(fol,'anni')
    annuali.append(ann.assign(blocco=name))
    a=data(fol,'costi_TR');b=data(fol,'taglie_TR')
    keys=['regola','scenario','segmento'];t=a.merge(b.groupby(keys,as_index=False)[['costo','n']].sum(),on=keys)
    assert np.max(abs(t.costo+t.costi))<1e-6 and np.array_equal(t.n_ordini,t.n)
    for s in ('ord22','ord47','forti'):
        z=quad.query('area=="TR"').merge(a[a.segmento==s],on=keys[:2]);assert abs(z[s]-z.totale).max()<1e-6
    for sc in S:
        c=data(fol,'criteri_'+sc).query("gruppo!='FULL'")
        assert len(c)==(1080 if fol==O else 900)
        for (m,k),v in c.groupby(['area','regola']):
            assert len(v)==30
            out.append(dict(blocco=name,area=m,scenario=sc,regola=k,ord22=v.ord22_Z.sum(),ord47=v.ord47_Z.sum(),forti=v.forti_Z.sum(),soglia=v.soglia_Z.sum(),
                 entrambi_costi=v.entrambi_costi.sum(),costi_22_rialzi=(v.entrambi_costi*v.ord22_Z*v.forti_Z).sum(),
                 cagr=v.cagr_Z.sum(),calo=v.calo_Z.sum(),tutti=v.tutti10.sum(),mediana_22=v.delta_22.median(),mediana_forti=v.rapporto_forti_Z.median(),
                 mediana_risp22=v.risparmio22.median(),mediana_risp82=v.risparmio82.median()))
    monthly=data(fol,'mensili')
    for m in ['TR','USA','EU']:
        b=monthly.query("area==@m and forte==1")
        for k in b.columns[4:]:
            w=(1+b[k]/100)/(1+b.Z/100)
            inc=b[k]-b.Z
            target.append(dict(blocco=name,area=m,regola=k,n=len(b),migliori=(inc>1e-7).sum(),pari=(abs(inc)<=1e-7).sum(),peggiori=(inc< -1e-7).sum(),
                               forte_perso=(b[k]<10-1e-7).sum(),migliore=b.mese.loc[w.idxmax()],peggiore=b.mese.loc[w.idxmin()],delta_minimo=inc.min(),
                               fattore=100*w.prod(),fattore_senza_migliore=100*w.prod()/w.max()))
for m in ['TR','USA','EU']:
    with ExitStack() as st:
        def get(f,k):return st.enter_context(np.load(f/f'{m}_{k}.npz'))
        nav=get(U,'nav');ref=get(W,'nav');ordini=get(U,'ordini');z=get(W,'ordini');act=get(U,'azioni')
        for k in ref.files:
            if k.endswith('_R'):np.testing.assert_array_equal(nav[k],ref[k]);np.testing.assert_array_equal(ordini[k],z[k])
        for g in G:
            with np.load(U/f'{m}_{g}_fit.npz') as db:
                y=db['y'][:,0];use=np.isfinite(y)&np.isfinite(db['pred'][:,0])
                r=db['turn'];p=db['pred'][:,0];base=db['cand'][:,0,0]
                yes=use&(p*r<1)
                def rmse(x):return np.sqrt(np.mean((x[use]-y[use])**2))*1e4 if use.any() else np.nan
                rec=dict(area=m,gruppo=g,proposte=len(y),valutabili=use.sum(),rmse_pb=rmse(p),rmse_media_pb=rmse(base),
                         teorici=yes.sum(),costo_attesa_sotto_fisso=(yes&(y*r<1)).sum())
                for k in 'RabijguP':
                    ar=act[f'lungo_{g}_c1_{k}']
                    rec[k+'_disponibili']=len(ar)
                    rec[k+'_rinvii']=int(ar[:,3].sum())
                    rec[k+'_rinvii_ingressi']=int(ar[ar[:,8]==0,3].sum())
                acquisti.append(rec)
write('sintesi_completa',pd.concat(combined,ignore_index=True));write('anni',pd.concat(annuali,ignore_index=True))
write('panieri',out);write('tenuta_rialzi',target);write('previsioni_tranche',acquisti)
v=pd.concat([pd.read_csv(x/'audit/totali.csv') for x in [O,q]],ignore_index=True)
assert len(v)==6 and v.errori.sum()==0 and v.conti.sum()==8448
print(v[['conti','saldi','ordini','errori']].sum().to_dict(),v.errore_max.max())
print(pd.DataFrame(acquisti).query("gruppo=='FULL'").round(2).to_string(index=False))
print(pd.DataFrame(target).query("area=='TR' and regola in ['g','P','R']").round(5).to_string(index=False))
