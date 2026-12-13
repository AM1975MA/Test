"""Reconcile all paths before testing the joint C01/T03 economic family."""
from setup_data import *
from prediction import parent
import json
import portafoglio as t3, conto as c
import statistica as stats

def save(x,name,zip=True):
 x.to_csv('results/'+name+('.csv.gz' if zip else '.csv'),index=False,
  compression=dict(method='gzip',mtime=0) if zip else None)

def get(key,arms):
 parts=[]
 for m in M:
  f=Path(f'tmp/base_{m}_{key}.pkl')
  if f.exists():parts.append(pd.read_pickle(f))
  for a in arms:
   d=Path(f'tmp/{m}_{a}')
   assert (d/'ok').is_file(),d
   x=pd.read_pickle(d/(key+'.pkl'))
   assert set(x.arm)<={a} and set(x.market)<={m}
   if len(x):parts.append(x)
 return pd.concat(parts,ignore_index=True)

def economic(arms):
 t3.ARMI=dict.fromkeys(arms,'R01')
 metrics=get('metriche',arms); months=get('mesi',arms)
 rec=get('riconciliazione',arms)
 pref=get('prefissi',arms);om=get('omissioni',arms)
 assert len(pref)==len(arms)*3*7
 assert len(rec)==(len(arms)+2)*3*4 and len(metrics)==3*len(rec)
 assert rec[['max_nav','max_quantity','max_cash','max_native']].max().max()<1.e-7
 assert rec.trail_changes.eq(0).all() and om.error.max()<1.e-7 and pref.err.max()<1.e-7
 assert months.inference_allowed.all()
 ks=['market','arm','scenario']
 main=metrics[metrics.period.eq('main')].set_index(ks).sort_index()
 np.testing.assert_allclose(months.groupby(ks).log.sum().sort_index(),main.log,atol=1.e-11,rtol=0.)
 base=months[months.scenario.eq('base')].pivot(index='month',columns=['market','arm'],values='log')
 assert base.index.tolist()==list(pd.period_range('2022-01','2026-10',freq='M').astype(str))
 assert np.isfinite(base).all().all()
 contrasts=[]; delta={}
 for m in M:
  for a in arms:
   for ref in ['UNICA','F7']+([parent(a)] if parent(a) else []):
    y=base[m,a]-base[m,ref]
    y=y.mask(y.abs()<1e-12,0.)
    delta[m,a,ref]=12*y
    def gap(col='cagr',case='base'):
     return main.at[(m,a,case),col]-main.at[(m,ref,case),col]
    contrasts.append(dict(market=m,arm=a,ref=ref,cagr=main.at[(m,a,'base'),'cagr'],maxdd=main.at[(m,a,'base'),'maxdd'],
     changes=main.at[(m,a,'base'),'changes'],delta=gap(),delta_dd=gap('maxdd'),min_stress=min(gap(case=s) for s in t3.SCENARI[1:]),
     totale_log=y.sum(),top3='|'.join(y.nlargest(3).index),residuo_log=t3.residuo(y),
     months_better=int(y.gt(0.).sum()),months_worse=int(y.lt(0.).sum())))
 mat=pd.DataFrame(delta);mat.columns.names=['market','arm','ref']
 bands=[]
 for block in stats.BLOCCHI:
  b=stats.bande(mat,block);b['verifica']=stats.controprova(mat,block,b);bands.append(b.reset_index())
 bands=pd.concat(bands,ignore_index=True)
 z=pd.DataFrame(contrasts)
 screen=t3.schermo(metrics,bands[bands.ref.isin(c.CONTROL)],z,om)
 for name,df in [('criteri',screen),('confronti',z),('riconciliazione',rec),('prefissi',pref),
                 ('principale',main.reset_index().query("scenario=='base'"))]:
  save(df,name,False)
 for name,df in [('bande_economiche',bands),('omissioni',om.assign(family=om.groupby(['market','arm','family'],sort=True).ngroup())),('metriche',metrics),('mesi',months)]:save(df,name)
 annual=months.assign(year=months.month.str[:4]).groupby(ks+['year']).log.agg(['sum','size']).reset_index()
 save(annual.assign(growth=np.expm1(annual['sum'])),'anni')
 print('T03',screen.groupby('arm').ok_economico.sum().to_dict(),flush=True)
 print('Positive lower limits',bands.query('block==6 and lo>0')[['market','arm','ref']].to_dict('records'),flush=True)
 print(z[z.ref.eq('UNICA')].pivot(index='arm',columns='market',values='delta').mul(100).round(3))
 print(z[z.ref.isin(['T2','R01'])].pivot(index='arm',columns='market',values='delta').mul(100).round(3))

if __name__=='__main__':economic(json.loads(Path('tmp/arms.json').read_text()))
