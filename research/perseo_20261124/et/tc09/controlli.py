"""Verifica di TC09, scissione descrittiva dei mesi positivi di Z, estrazione registri."""
from conto import *
import json
methods=['PC','Z','I150']
def request():
    for m in AREAS:
        with np.load(P/f'{m}_conti.npz') as z:
            for k in methods:
                a=z['2024_c1_'+k]/z['fx2024']
                (P/f'{m}_{k}.json').write_text(json.dumps(dict(returns=(a[1:]/a[:-1]-1).tolist(),periods_per_year=252,mar=0,benchmark_sharpe=0),allow_nan=False))
def check():
    table=pd.read_csv(R/'conti.csv');resp=json.loads((P/'risposte.json').read_text())
    fees=[];risk=[];parts=[];moves=[];curves=[];signalsout=[]
    for m in AREAS:
        with np.load(P/f'{m}_piani.npz') as plan,np.load(P/f'{m}_conti.npz') as z:
            dates=pd.DatetimeIndex(plan['date']);names=plan['nomi']
            u=pd.read_csv(P/'calendario.csv').query('area==@m and fase==0')
            sig=pd.read_parquet(P/f'{m}_segnali.parquet').set_index(['data','j'])
            for row in u.itertuples():
                top=dict(area=m,data=row.data,numero=row.n)
                for i,j in enumerate([row.j1,row.j2],1):
                    if j>=0:
                        v=sig.loc[pd.Timestamp(row.data),j]
                        assert v.alto and v.adv>=1e6
                        top.update({f'scelta{i}':names[j],f'p{i}':v.p,f'continuita{i}':v.freq,f'adv{i}':v.adv})
                signalsout.append(top)
            for year in [2024,2020]:
                fx=z['fx'+str(year)];ds=dates[-len(fx):]
                for sc in S:
                    frame=pd.DataFrame({'data':ds,'area':m,'avvio':year,'scenario':sc})
                    monthly={}
                    for k in VARS:
                        tok=f'{year}_{sc}_{k}';a=z[tok]/fx;o=z[tok+'_ordini'];reg=z[tok+'_registro']
                        assert np.isclose(a[0],10000) and np.isclose(a[-1],reg[-1,:3].sum()/fx[-1])
                        frame[k]=a
                        if k in methods:
                            j=dates[o['day']]
                            d=pd.DataFrame(o);d['data']=j;d['etf']=names[o['id']]
                            d=d.assign(area=m,avvio=year,scenario=sc,metodo=k,valuta=('USD' if m=='USA' else 'EUR'))
                            moves.append(d)
                        if year!=2024:continue
                        mo=np.flatnonzero(~ds.to_period('M').duplicated())
                        monthly[k]=np.diff(np.log(a[mo]))
                        if k not in methods:continue
                        # Stessa sequenza di quantità e prezzi. Le sole commissioni sono aggiunte alla cassa senza reinvestirle.
                        fees.append(dict(area=m,scenario=sc,metodo=k,eseguiti=len(o),netto=a[-1],senza_spese_stessi_ordini=a[-1]+o['fee'].sum()/fx[-1],
                            saldo_cassa=reg[-1,0]/fx[-1],proventi=reg[-1,1]/fx[-1],titoli=reg[-1,2]/fx[-1]))
                        if sc!='c1':continue
                        val=resp[m+'_'+k]
                        t=table.query('area==@m and avvio==2024 and scenario==@sc and metodo==@k').iloc[0]
                        orig=np.array([(a[-1]/a[0])**(252/(len(a)-1))-1,t.dd_pct/100,t.vol_pct/100,t.sharpe])
                        other=np.array([val[x] for x in ('annualized_return','max_drawdown','annualized_volatility','sharpe_annualized_naive')])
                        assert np.max(abs(orig-other))<1e-9
                        risk.append(dict(area=m,metodo=k,n=len(a)-1,tc_ann252=other[0],tc_dd=other[1],tc_vol=other[2],
                                tc_sharpe=other[3],max_errore=np.max(abs(orig-other)),input_sha256=hashlib.sha256((P/f'{m}_{k}.json').read_bytes()).hexdigest()))
                    if year==2024:
                        b=monthly['Z']>=np.log(1.1)
                        for group,mask in [('Z10',b),('resto',~b)]:
                            parts.append(dict(area=m,scenario=sc,gruppo=group,n=mask.sum(),date=' '.join(ds[mo[:-1]][mask].strftime('%Y-%m')),
                               **{k:100*np.expm1(s[mask].sum()) for k,s in monthly.items()}))
                    curves.append(frame)
    save(risk,'verifica_tc');save(fees,'spese');save(parts,'scomposizione')
    pd.DataFrame(signalsout).to_csv(P/'scelte.csv',index=False)
    pd.concat(moves).to_csv(P/'eseguiti.csv.gz',index=False,compression={'method':'gzip','mtime':0})
    pd.concat(curves).to_csv(P/'patrimonio_eur.csv.gz',index=False,compression={'method':'gzip','mtime':0})
    print(pd.DataFrame(parts).query("scenario=='c1'").drop(columns='date').round(2).to_string(index=False))
    print(pd.DataFrame(fees).query("scenario=='c1'").round(2).to_string(index=False))
    print('Errore massimo TradingCalc',max(x['max_errore'] for x in risk))
if __name__=='__main__':request() if 'prepare' in sys.argv else check()
