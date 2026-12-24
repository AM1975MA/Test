from pathlib import Path
src=Path('eq19/stat.py').read_text().replace("Path('eq19')","Path('eq19d')").replace("Path('tmp19')","Path('tmp19d')")
src=src[:src.index(' for A,B in ')]+" for A,B in [('R149','PRIMO'),('R149','META')]:"+src[src.index('\n  a,b=ret'):]
src=src.replace("('R149','U109')","('R149','PRIMO')").replace("stats.contro=='U109'","stats.contro=='PRIMO'").replace("condizione economica EQ20","quattro segni vs primo")
exec(src)
assert len(stats)==8
print(stats[['scenario','perimetro','contro','differenza','senza1','senza3','inf_estesa','sup_estesa','fino2023','dal2024']].to_string(index=False))
cols=['cagr','dd','sharpe','sortino','costi','ordini','cassa','finale','oltre_volume','acquisti_oltre']
print(y.query("j==90").set_index(['strategia','scenario'])[cols].round(5).to_string())
print(summary.query("versione=='volume' and scenario in ['base','congiunto']")[['scenario','modello','cagr','dd','mediana']])
rows=[]
for s,f in y[y.j<90].groupby('scenario'):
 for b in ['PRIMO','META','SECONDO','U109']:
  for k in ['cagr','dd','sharpe','cassa']:
   z=f.pivot(index='j',columns='strategia',values=k)
   r=z.R149-z[b];rows.append([s,b,k,r.median(),(r>1e-10).sum(),(r< -1e-10).sum()])
df=pd.DataFrame(rows,columns=['scenario','contro','metrica','mediana','maggiori','minori'])
out(df,'scarti');print(df[df.scenario.isin(['base','congiunto'])].to_string(index=False))
