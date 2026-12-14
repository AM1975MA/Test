from osserva import calcola
from piani import *
def verify():
    from osserva import digest
    audits=[];ev=[];angle=[]
    folder=Path('esempio');folder.mkdir(exist_ok=True)
    for m in M:
        rows=leggi(m).query('src=="T00" and slot==slot')
        z=dict(np.load(D/(m+'.npz')))
        days=pd.DatetimeIndex(z['dates'])
        for date,a in rows.groupby('date'):
            if len(a)!=2:continue
            u=a.sort_values('slot')
            inputs=[]
            for e in u.itertuples(index=False):
                i,j=e.i,e.j
                inputs.append(pd.DataFrame(dict(market=m,slot=e.slot,ticker=e.ticker,date=days[i-87:i].strftime('%Y-%m-%d'),**{k:z[k][i-87:i,j] for k in ['open','high','low','close','volume']})))
            x=pd.concat(inputs,ignore_index=True)
            result=calcola(x,date)
            v=pd.DataFrame(result['series'],dtype=object)
            for k in ['D','Im','I','Dc','B','S','B_21']:
                test=v[k].to_numpy(dtype=float)
                want=u[k].to_numpy(dtype=float)
                if k=='Dc':want[~u.same86.to_numpy()]=np.nan
                np.testing.assert_allclose(test,want,rtol=0,atol=2.e-10,equal_nan=True)
            audits.append(dict(market=m,date=date,common=result['common']['D'],A=u.iloc[0].ticker,B=u.iloc[1].ticker))
            if m=='USA' and date=='2024-03-04':
                x.to_csv(folder/'barre.csv',index=False)
                try:calcola(x,x.date.max());raise AssertionError
                except ValueError:pass
                bad=x.copy();bad.loc[bad.slot=='A','close']=np.nan
                assert calcola(bad,date)['common']['D']=='dato insufficiente'
            if result['common']['D'] not in ['rialzo','calo'] or u.retM.isna().any():continue
            vec=u.D.to_numpy()+1j*u.Im.to_numpy()
            margin=np.degrees(np.arcsin(np.clip(abs(vec.real)/abs(vec),0,1)))
            np.testing.assert_allclose(margin,v.margin_deg.astype(float),atol=2.e-8,rtol=0)
            pred=np.sign(vec.real*u.trend.to_numpy())
            assert pred[0]==pred[1]
            rr=u.retM.mean()
            ev.append(dict(market=m,date=date,margine=margin.min(),mA=margin[0],mB=margin[1],A=u.iloc[0].ticker,B=u.iloc[1].ticker,modmin=min(abs(vec)),complete=u.same86.all(),prediction=pred[0],r=rr,hit=rr*pred[0]>0))
            for shift in [-63.25808105217477,-30.,-15.,0.,15.,30.,63.25808105217477]:
                y=np.sign((vec*np.exp(1j*np.deg2rad(shift))).real*u.trend.to_numpy())
                angle.append(dict(market=m,date=date,shift=shift,complete=u.same86.all(),retained=(pred==y).all(),reverse=(pred!=y).all(),unclear=y[0]!=y[1],call=y[0] if y[0]==y[1] else 0,ret=rr))
    save(pd.DataFrame(audits),'registro.csv')
    t=pd.DataFrame(ev);y=pd.DataFrame(angle)
    save(t,'margine.csv');save(y,'rotazione.csv')
    ref=pd.read_csv(O/'previsioni_comuni.csv').query("signal=='D'").sort_values(['market','mo'])
    t=t.sort_values(['market','date'])
    assert (t.date.str[:7].to_numpy()==ref.mo.to_numpy()).all()
    np.testing.assert_equal(t.prediction.to_numpy(),ref.pred.to_numpy())
    np.testing.assert_allclose(t.r,ref.ret,atol=2.e-12)
    out=[]
    for m,g in t.groupby('market'):
        for d in [0,15,30,63.258]:
            z=g[g.margine>d]
            out.append(dict(market=m,deg=d,remain=len(z),n=len(g),hit=z.hit.sum(),down=(z.prediction<0).sum(),median=g.margine.median()))
    print(pd.DataFrame(out).to_string(index=False))
    save(pd.DataFrame(out),'tolleranza.csv')
    print(y[y['shift']<-60].groupby('market')[['retained','reverse','unclear']].sum())
if __name__=='__main__':verify()
