from market import *
rows=[]
for m in ['TR','USA','EU']:
    with np.load(f'p09/{m}_piani.npz') as u:dt=pd.DatetimeIndex(u['date'])
    mo,months=cal(dt)
    v=np.load(P/f'conto_{m}_c1_Z.npz')['v'][mo[0]:mo[-1]+1]
    raw=(P/f'check_{m}.json').read_bytes();ans=(P/f'res_{m}.json').read_bytes()
    a=json.loads(ans);r=v[1:]/v[:-1]-1
    np.testing.assert_array_equal(r,json.loads(raw)['returns'])
    orig=np.array([(v[-1]/v[0])**(252/len(r))-1,dd(v)/100,r.std(ddof=1)*np.sqrt(252),r.mean()/r.std(ddof=1)*np.sqrt(252)])
    other=np.array([a[k] for k in ['annualized_return','max_drawdown','annualized_volatility','sharpe_annualized_naive']])
    np.testing.assert_allclose(orig,other,atol=1.e-9,rtol=0.)
    rows.append(dict(area=m,versione=a['_method']['release'],n=len(r),annuo252=other[0],dd=other[1],vol252=other[2],sharpe=other[3],errore=abs(orig-other).max(),richiesta=hashlib.sha256(raw).hexdigest(),risposta=hashlib.sha256(ans).hexdigest()))
save(rows,'tc')
t=pd.read_csv(O/'conti.csv');q=pd.read_csv(O/'mensili_conti.csv')
assert len(t)==3*4*14*5 and len(q)==3*4*14*36
for (m,s,k),g in q.groupby(['area','sc','regola']):
    v=t[(t.area==m)&(t.sc==s)&(t.regola==k)&(t.periodo=='2022-24')].iloc[0]
    np.testing.assert_allclose([v.tot,v.ordinari,v.picchi],[(np.prod(1+u/100)-1)*100 for u in [g.r,g.r[~g.picco],g.r[g.picco]]],atol=1.e-7,rtol=1.e-8)
a=pd.read_csv(O/'universi.csv').query("universo=='liquidi'").sort_values(['area','mese'])
b=pd.read_csv(O/'mesi.csv').sort_values(['area','mese'])
for k,j in [('n','n'),('coppia','coppia'),('oltre2','due'),('positivi','positivi')]:np.testing.assert_allclose(b[k],a[j])
print('Esiti TC e saldi verificati')
