from core import *
import hashlib
def data(name):
    return pd.read_csv(O/(name+'.csv'))
def check():
    for src in (P/'et12',P/'et20'):
        manifest=(src/'SHA256SUMS').read_text().splitlines()
        for row in manifest:
            h,f=row.split('  ',1);assert hashlib.sha256((src/f).read_bytes()).hexdigest()==h,f
        print(src.name,len(manifest))
    checks=data('parita')
    assert len(checks)==36 and checks.error.max()<1e-6
    stress=data('costi_fissi')
    fixed=data('frontiera').query('not flat')
    a=data('fissi_log').query('not flat')
    y=(pd.Timestamp('2026-11-02')-pd.Timestamp('2022-01-03')).days/365.2425
    rr=a.iloc[:,3:].to_numpy()
    np.testing.assert_allclose(np.expm1(rr.sum(1)/y),fixed.cagr,atol=2e-9,rtol=0.)
    annual=[];years=a.columns[3:].str[:4]
    for i,rec in enumerate(a.itertuples(index=False)):
        for year in sorted(set(years)):
            sub=rr[i,years==year]
            annual.append(dict(market=rec.market,k=rec.k,year=year,months=len(sub),ret=np.expm1(sub.sum())))
    write(annual,'annuali')
    assert len(data('previsioni'))==1020 and (data('previsioni').month>data('previsioni')['last']).all()
    assert len(data('perturbazioni'))==384 and len(data('solo_perturbazioni'))==384
    assert len(data('rotazioni'))==198 and len(data('potenza'))==9
    for m in M:
        exe=data('esecuzione').query("market==@m and rule=='E14'").set_index('scenario')
        stress2=stress.query('market==@m and k==2').set_index('scenario')
        for sc in SC:
            b=stress2.loc[sc] if sc!='base' else fixed.query('market==@m and k==2').iloc[0]
            for field in ('cagr','mdd','vol','es5','orders','stops'):assert abs(b[field]-exe.loc[sc,field])<1e-8
        pl=data('composizioni').query("market==@m")
        assert (pl.n==pl.requested).all()
        assert all(len(set(s.split('|')))==k for s,k in zip(pl.basket,pl.n))
        for kind in ['Uno','Ridge','E14','Media','Varianza']:
            sig=data('mesi').query("market==@m and rule==@kind and scenario=='base' and not cluster")
            assert len(sig)==34
            year=(pd.Timestamp('2026-11-02')-pd.Timestamp('2024-01-02')).days/365.2425
            z=data('adattive').query("market==@m and rule==@kind and scenario=='base' and not cluster").iloc[0]
            assert abs(np.expm1(sig.logret.sum()/year)-z.cagr)<1.e-7
        a1=data('solo_perturbazioni').query("market==@m").set_index('draw')
        a2=data('perturbazioni').query("market==@m").set_index('draw')
        for v in ['cagr','mdd','es5']:
            np.testing.assert_allclose(a1[v]-a2[v],a1['d'+v],atol=2e-9,rtol=0.)
        e=data('potenza_input').query("market==@m")
        mubar=e.U.mean()
        b=(np.log(np.exp(12*mubar)+.01)-12*e.E.mean())/(12*e.discord.mean())
        assert abs(np.exp(12*(e.E+b*e.discord).mean())-np.exp(12*mubar)-.01)<1.e-9
    print('controlli completati')
if __name__=='__main__':check()
