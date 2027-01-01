from base import *
from stats import group,periods
def main():
    x=pd.read_parquet(P/'esiti.parquet');v=pd.read_parquet(P/'mensili_conti.parquet')
    y=v[v.sc=='c1'].merge(x[['area','gruppo','mese','soglia']],on=['area','gruppo','mese'],validate='many_to_one')
    y['classe']=np.select([y.soglia.isna(),y.z>y.soglia],['ND','alto'],'resto')
    rows=[]
    for (m,g,k),a in y.groupby(['area','gruppo','metodo']):
        for per in periods:
            t=group(a,per);r=t.r.to_numpy();z=t.z.to_numpy();cut=t.soglia.to_numpy()
            hi=z>cut;lo=(z<=cut);nd=np.isnan(cut)
            metric=lambda mask:compound(r[mask]) if mask.sum()>0 else np.nan
            rows.append(dict(area=m,gruppo=g,metodo=k,periodo=per,n=len(r),alti=hi.sum(),resto=lo.sum(),nd=nd.sum(),tot=compound(r),
                 r_alti=metric(hi),r_resto=metric(lo),r_nd=metric(nd),peggiori=((r<z-1.e-9)&hi).sum(),propri=(r>cut).sum()))
    result=pd.DataFrame(rows);save(result[result.gruppo=='FULL'],'classi_Z')
    result.to_parquet(P/'classi_Z.parquet',index=False)
    save(y[(y.gruppo=='FULL')&(y.metodo=='Z')],'classi_mesi')
    checks=[]
    for m in AREAS:
        with np.load(f'data/sim8/{m}_mercato.npz') as c:ix=c['mo'][[24,60]]
        with np.load(P/'conti'/f'{m}_FULL.npz') as f:
            for k in ['R','R2']:
                key=m+'_'+k;raw=(P/f'check_{key}.json').read_bytes();ans=(P/f'res_{key}.json').read_bytes()
                a=json.loads(ans);nav=f['c1'+k][ix[0]:ix[1]+1];r=nav[1:]/nav[:-1]-1
                np.testing.assert_array_equal(r,json.loads(raw)['returns'])
                orig=np.array([(nav[-1]/nav[0])**(252/len(r))-1,dd(nav)/100,r.std(ddof=1)*np.sqrt(252),r.mean()/r.std(ddof=1)*np.sqrt(252)])
                other=np.array([a[t] for t in ['annualized_return','max_drawdown','annualized_volatility','sharpe_annualized_naive']])
                np.testing.assert_allclose(orig,other,atol=1.e-9,rtol=0.)
                checks.append(dict(area=m,metodo=k,versione=a['_method']['release'],n=len(r),annuo252=other[0],dd=other[1],vol252=other[2],sharpe=other[3],errore=abs(orig-other).max(),richiesta=hashlib.sha256(raw).hexdigest(),risposta=hashlib.sha256(ans).hexdigest()))
    save(checks,'tc')
if __name__=='__main__':main()
