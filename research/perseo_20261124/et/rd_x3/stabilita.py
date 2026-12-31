from modello import *
from valuta import save
import itertools
base=pd.read_csv(P/'calendario_date.csv')
ref=pd.read_csv(P/'giorni_festivi.csv')
key=ref[(ref.insieme=='primario')&(ref.misura=='volume')][['area','data','evento']]
g=base[base.gruppo=='festivo'].merge(key,on=['area','data'],validate='m:1',how='left')
assert g.evento.notna().all()
g['anno']=g.data.str[:4]
g['guadagno']=g.mse_base-g.mse_calendario
summary=[];checks=[]
for (m,s),a in g.groupby(['area','insieme']):
    for field in ('anno','evento','data'):
        for i in sorted(a[field].unique()):
            v=a[a[field]!=i]
            summary.append(dict(area=m,insieme=s,criterio=field,tolto=i,n=len(v),
                  riduzione_mse_pct=100*(1-v.mse_calendario.mean()/v.mse_base.mean())))
        # Ulteriore controllo descrittivo di sensibilità alle festività ripetute.
        if field=='data':continue
        effects=a.groupby(field).guadagno.sum().to_numpy()
        signs=np.array(list(itertools.product([-1,1],repeat=len(effects))))
        checks.append(dict(area=m,insieme=s,gruppi=field,livelli=len(effects),
                    gruppi_positivi=(effects>0).sum(),p_sotto_simmetria=np.mean(abs(signs@effects)>=abs(effects.sum())-1.e-12)))
save(summary,'stabilita');save(checks,'simmetria')
print(pd.DataFrame(summary).groupby(['area','insieme','criterio']).riduzione_mse_pct.agg(['min','max']))
print(pd.DataFrame(checks))
