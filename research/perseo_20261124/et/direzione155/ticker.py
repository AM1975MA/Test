from pathlib import Path
src=Path('direzione155/audit.py').read_text()
src=src.replace('res=[];clip=[]',"""# Dopo le misure principali. Solo informazioni già osservate, senza usare gli esiti.
assert all(g.date.is_monotonic_increasing for _,g in f.groupby(['m','ticker']))
hist=f.groupby(['m','ticker'])[cols].expanding(min_periods=6)
mu=hist.mean().groupby(level=[0,1]).shift().droplevel([0,1]).sort_index()
sd=hist.std(ddof=0).groupby(level=[0,1]).shift().droplevel([0,1]).sort_index()
own=((features-mu)/sd.where(sd>1e-8)).clip(-4,4)
own['missing']=features['missing']
mask=f.date>='2024'
print(own.loc[mask].isna().groupby(f.m).mean().round(3).to_string())
res=[];clip=[]""")
src=src.replace("('units',features),('z',features),('vol',adj),('pct',pct)","('own',own),('z',features),('pct',pct)")
src=src.replace("put(pd.DataFrame(clip","if False:put(pd.DataFrame(clip").replace("'pred.csv.gz'","'ticker.csv.gz'").replace("'freq','units','z','vol','pct'","'freq','own','z','pct'").replace("'summary'","'summary_ticker'").replace("'monthly'","'monthly_ticker'")
exec(src)
