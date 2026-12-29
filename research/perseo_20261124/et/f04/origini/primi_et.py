"""Verifica indipendente delle misure economiche di ET05–09 dai valori giornalieri originali."""
from riesegui import *
files=ingressi(sys.argv[1])
test=[]
def check(n,componente,nbase,o,c):
    a,b=np.array(o,float),np.array(c,float)
    assert a.shape==b.shape and a.size and np.isfinite(a).all() and np.isfinite(b).all()
    d=np.abs(a-b)
    tab=['ET0'+str(n),componente,nbase,len(a),a.size,1e-8,int((d>1e-8).sum()),float(d.max())]
    print(*tab,flush=True);test.append(tab)
def verifica(n):
    a=zipfile.ZipFile(files[f'Perseo_ET0{n}_Ricerca.zip'])
    def df(k):return pd.read_csv(io.BytesIO(a.read(f'et0{n}/results/'+k)),compression='gzip' if k.endswith('.gz') else None,float_precision='round_trip')
    ser={}
    def values(r):
        suff=r.period if n==7 else ('serie' if n==9 else 'nav')
        stem=r.market+'_'+suff
        if stem not in ser:
            g=df(stem+'.csv.gz');g.index=pd.to_datetime(g.pop('date'))
            assert not g.index.duplicated().any() and g.index.is_monotonic_increasing
            ser[stem]=g.loc['2022':] if n in [5,6] else g
        col=(r.arm+'__'+r.stage if n==5 else r.rule)+'__'+r.scenario
        if col=='benchmark__passivo__base':col='benchmark'
        return ser[stem][col]
    s=df('sintesi.csv' if n<9 else 'conti.csv')
    o=[];c=[];nobs=0
    for r in s.itertuples():
        v=values(r);nobs+=len(v)
        q=v.iloc[-1]/v.iloc[0];yr=(v.index[-1]-v.index[0]).days/365.2425
        o.append([r.capital,r.cagr,r.mdd])
        c.append([q*1e4,np.expm1(np.log(q)/yr),(v/v.cummax()-1).min()])
    check(n,'Capitale, CAGR, perdita massima',nobs,o,c)
    o=[];c=[];ann=df('annuali.csv')
    if n in (5,6):
        for _,r in ann.iterrows():
            v=values(r)
            for y in range(2022,2027):
                lo=v.loc[str(y)].iloc[0];hi=v.loc[str(y+1)].iloc[0] if y<2026 else v.iloc[-1]
                o.append(r[str(y)]);c.append(hi/lo-1)
    else:
        for r in ann.itertuples():
            v=values(r)
            o.append(r.ret);c.append(v.loc[r.end]/v.loc[r.start]-1)
    check(n,'Rendimenti per anno',nobs,o,c)
for n in range(5,10):verifica(n)
with open('ricalcoli_et.csv','w') as f:
    w=csv.writer(f);w.writerow(['sigla','componente','righe_fonte','righe_verificate','numeri','tolleranza_assoluta','fuori_tolleranza','errore_max']);w.writerows(test)
