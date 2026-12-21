"""Pareggi, controlli al 100%, concentrazione, costi e cambio a parità di calendario."""
from finish import *
from robust import Y
def additional():
 setup();loadpred('train','valid')
 ly.PRED[0]=train(('D',0))
 r=json.loads((OUT/'ricette.json').read_text())
 rec={k:Recipe(**v) for k,v in r.items() if k in ['UNICA','E14','E0414','E0414+C','MAIN','EXTRA','MAX900','M_no_shock']}
 rec['POST']=Recipe(**json.loads((OUT/'post.json').read_text())['spec'])
 rec['E0244_F7']=replace(rec['EXTRA'],typ='NO_CLUSTER')
 data=tag(evaluate([0]+TRAIN+VALID,rec,True))
 p=data[data.r>0]
 full=data[(data.r==0)].drop(columns=MONTH)
 write(full,'integrali.csv');write(summary(p),'confronti.csv')
 write(summary(p[p.scenario=='base'],extra=['market']),'confronti_mercato.csv')
 write(summary(p[p.scenario=='base'],extra=['pct']),'confronti_taglia.csv')
 write(summary(p[p.scenario=='base'],extra=['split']),'confronti_fase.csv')
 write(summary(p[p.scenario=='base'],extra=['market','pct']),'confronti_nove.csv')
 write(p[p.name=='E0244_F7'],'pareggio.csv.gz')
 dd=p.pivot(index=['market','r','scenario'],columns='name',values='dd')
 diff=dd.sub(dd.UNICA,axis=0).groupby(level=[0,1]).max()
 a=(diff<=.01000000001).sum().to_frame('rispettati')
 a['violati']=900-a.rispettati
 a['med_peggioramento_massimo']=diff.median()
 write(a.reset_index(),'rischio.csv')
 check=pd.read_csv(OUT/'post_conti.csv.gz');check=check[check.scenario=='base'].sort_values(['r','market'])
 np.testing.assert_allclose(check.cagr,p[(p.scenario=='base')&(p.name=='POST')].sort_values(['r','market']).cagr,atol=1.e-10)
 # Calcolo dei costi di trasferimento sul controvalore mosso in entrambe le direzioni.
 d=pd.read_csv(OUT/'calendario.csv');days=pd.DatetimeIndex(d.comune)
 costs=[]
 for n in ['EXTRA','MAIN','UNICA','POST']:
  nav=[]
  for m in M:
   if n=='POST':
    x=np.load(OUT/f'nav_{m}_{n}.npz');v=x['nav']
   else:
    x=np.load(OUT/f'nav_{m}.npz');v=x['nav'][:,list(x['strategies']).index(n)]
   ix=pd.DatetimeIndex(x['days']).get_indexer(days);assert min(ix)>=0
   nav.append(v[:,ix[1:]]/v[:,ix[:-1]])
  for nmix,g in [('MIX',[0,1,2]),('USA+TR',[0,2])]:
   for fx in [-.10,0,.10]:
    a=np.stack(nav)[g].copy();a[0]*=(1+fx)**(Y/58)
    q=a.mean(0);turn=np.abs(a/a.sum(0,keepdims=True)-1/len(g)).sum(0);turn[:,-1]=0.
    for cost in [0,.003]:
     c=(q*(1-turn*cost)).prod(1)**(1/Y)-1
     costs.append([n,nmix,fx,cost,*np.percentile(c,[10,50,90])])
 write(pd.DataFrame(costs,columns='name mix usd_variation cost p10 med p90'.split()),'cambio_comune.csv')
 print(a.shape,flush=True)
if __name__=='__main__':additional()
