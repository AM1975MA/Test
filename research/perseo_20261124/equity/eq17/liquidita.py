from pathlib import Path
src=Path('eq17/conti.py').read_text().split('for version,barfile,rules in')[0]
exec(src)
version='volume';barfile='tmp17/barre.npz';rules=['C','H','G']
# Sensibilità ex post. Il controllo usa il volume dell'intera seduta per porre un limite superiore agli acquisti.
run_source=run_source.replace(" name='P';limits=limitsP;b=1"," name='P';limits=limitsP;b=1;limits[:,cols]=np.minimum(limits[:,cols],np.nan_to_num(volume))")
exec(run_source)
x=pd.DataFrame(rows);x.to_csv(T16/'limite_seduta.csv',index=False)
u=x.query("scenario=='base' and partenza==0")
print(u.query('paniere==0')[['regola','cagr','dd','ordini','oltre_volume','volume_zero']])
print(u[u.paniere!=0].groupby('regola').agg({'cagr':'median','oltre_volume':'sum'}))
print('eccezioni')
v=pd.read_csv(T16/'controllo_ordini.csv');v=v[~v.validata|(v.volume<v.quote.abs())].copy()
def ft(row):
 f=T16/'ft'/(row.symbol[:-3]+'_full.csv.gz')
 if not f.exists():return np.nan
 return pd.read_csv(f,index_col=0).v.get(row.data,np.nan)
y=v[['symbol','data']].drop_duplicates();y['volume_FT']=y.apply(ft,axis=1)
v=v.merge(y);v.to_csv(T16/'ordini_riscontro.csv',index=False)
print(v.query('paniere==0').to_string(index=False))
print(v[~v.validata].groupby('symbol').volume_FT.agg(['min','max','count','size']))
