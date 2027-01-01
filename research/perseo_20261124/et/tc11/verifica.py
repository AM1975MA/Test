"""Verifica di metriche e controlli trasversali. Ricostruzione delle richieste anonime."""
from motivo import *
def verify():
    out=[];res={}
    first='prepara' in sys.argv
    if not first:res=json.loads((P/'risposte.json').read_text())
    for m in areas:
        with np.load(P/f'{m}_conti.npz') as z:
            seen={}
            for k in ['Z','I150','D_best','F_PC','F_A','T_A','Due_A','Due_PC','F5_PC','T_PC','N_A','SoloS_A','SoloP_A','DP5_A']:
                v=z['c1_'+k];ret=v[1:]/v[:-1]-1
                args=dict(returns=ret.tolist(),periods_per_year=252,mar=0,benchmark_sharpe=0)
                data=json.dumps(args,allow_nan=False)
                sha=hashlib.sha256(data.encode()).hexdigest()
                code=seen.setdefault(sha,m+'_'+k)
                (P/(code+'.json')).write_text(data)
                if first:continue
                g=res[code];ex=np.array([(v[-1]/v[0])**(252/len(ret))-1,min(v/np.maximum.accumulate(v)-1),ret.std(ddof=1)*np.sqrt(252),ret.mean()/ret.std(ddof=1)*np.sqrt(252)])
                calc=np.array([g[c] for c in ('annualized_return','max_drawdown','annualized_volatility','sharpe_annualized_naive')])
                err=max(abs(calc-ex));assert err<1e-9
                out.append(dict(area=m,metodo=k,richiesta=code,n=len(ret),ann252=calc[0],dd=calc[1],vol=calc[2],sharpe=calc[3],errore_max=err,sha256=sha))
    if first:return
    write(out,'tradingcalc')
    a=pd.read_csv(R/'conti.csv');f=pd.read_csv(R/'mesi.csv');p=pd.read_csv(R/'placebo.csv')
    s=pd.read_csv(R/'scelte.csv');g=pd.read_csv(R/'diagnosi_S.csv')
    assert len(s)==132 and g.ammessi.sum()==120 and (s.ultima_fine<s.stima).all() and (s.stima<s.fine).all()
    assert len(a)==3*4*31 and len(f)==len(a)*31 and len(p)==3*13*22
    assert (a.errore<1e-6).all() and (a.cassa_min>=-1.e-6).all()
    assert (a.loc[a.metodo.isin(['D_A','D_PC','D_best']),'vsZ']==0).all()
    rows=[]
    for (m,sc,k),u in f.groupby(['area','scenario','metodo']):
        b=a[(a.area==m)&(a.scenario==sc)&(a.metodo==k)].iloc[0]
        u=u.sort_values('mese');assert len(u)==31 and u.mese.is_unique
        np.testing.assert_allclose(1e4*np.cumprod(1+u.r_pct/100),u.nav,atol=1.e-4,rtol=0)
        np.testing.assert_allclose(u.nav.iloc[-1],b.saldo,atol=1.e-4)
        t=u[u.attivo==1];assert len(t)==22
        for cond,name in [(t.forte==0,'ord_pct'),(t.forte==1,'forti_pct'),(t.Z5==1,'oltre5_pct')]:
            np.testing.assert_allclose(cp(t.loc[cond,'r_pct']/100),b[name],atol=1e-6,equal_nan=True)
        if sc=='c1' and k in p.metodo.unique():
            v=p[(p.area==m)&(p.metodo==k)]
            rows.append(dict(area=m,metodo=k,saldo=b.saldo,rango=int(1+(v.saldo>b.saldo+1e-6).sum()),pari_incluso=int((abs(v.saldo-b.saldo)<=1e-6).sum()),n=len(v),
             mediana_altri=v[v.rotazione>0].saldo.median(),p_descrittivo=(v.saldo>=b.saldo-1e-6).mean()))
    write(rows,'traslazioni')
    a.groupby(['area','scenario']).agg(conti=('saldo','size'),distinti=('hash_nav','nunique'),scarto_max=('errore','max'),cassa_min=('cassa_min','min')).to_csv(R/'controlli.csv',float_format='%.11g')
    print(len(a),'conti',len(f),'mesi',len(res),'richieste',len(out)*4,'confronti',max(t['errore_max'] for t in out))
if __name__=='__main__':verify()
