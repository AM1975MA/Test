from unica import *
g=pd.read_csv("W02/segnali.csv",parse_dates=['data']).query('area==@m and data>="2022-04-01" and tipo=="R" and offset==0')
ix=dates.get_indexer(g.data)
v,f,rec=run(ix,g[['a','b']].values)
print(m,len(v),len(f),rec['errore'])
if whole:assert abs(v[-1]-21799.37508343836)<1e-6
