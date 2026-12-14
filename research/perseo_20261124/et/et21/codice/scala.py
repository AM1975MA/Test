from stima import *
from valuta import stats
def test(arg):
    h,name,seed=arg;t,cuts=dati(h)
    f=pd.read_csv(O/'variabili.csv.gz',float_precision='round_trip')
    b={'Diretto':f.R_ET20*1.e6,'Scala':f.r1,'Semplice':f.e1*np.sqrt(f.var63)*1.e4}[name]
    x=np.column_stack([mat('Q'),b.fillna(0.)])
    p=np.full(len(x),np.nan);v=p.copy()
    for i,j,w,y,info in cuts:p[j],v[j]=pred(x[i],x[j],y,w,seed)
    assert np.isfinite(p[t.index]).all()
    return t.assign(seed=seed,model=name,prob=p[t.index],amount=v[t.index])
def main():
    args=[(h,s,v) for h in ['M','21'] for s in ['Diretto','Scala','Semplice'] for v in [SEED,11,37]]
    with ProcessPoolExecutor(max_workers=6) as pool:a=pd.concat(list(pool.map(test,args)),ignore_index=True)
    ref=pd.read_csv(O/'previsioni_alberi.csv.gz',dtype={'h':str},parse_dates=['date'],float_precision='round_trip')
    d=a.merge(ref[K+['h','Q','Q_11','Q_37']],on=K+['h'],validate='m:1')
    d['base']=np.select([d.seed==11,d.seed==37],[d.Q_11,d.Q_37],default=d.Q)
    save(d,'scala_dettaglio.csv.gz')
    com=pd.read_csv(D/'mesi.csv').month
    f=d[d.date.dt.strftime('%Y-%m').isin(com)&d.valid&(d.position>0)].copy()
    f['diff']=((f.ret>0)-f.base)**2-((f.ret>0)-f.prob)**2
    f['delta']=((f.prob>.5)==(f.ret>0)).astype(float)-((f.base>.5)==(f.ret>0)).astype(float)
    r=f.groupby(['h','market','model','seed'])[['diff','delta']].mean().reset_index()
    save(r,'scala.csv')
    print(r.query('h=="M"').groupby(['market','model'])[['diff','delta']].mean())
if __name__=='__main__':main()
