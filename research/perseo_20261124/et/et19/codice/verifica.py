from ultima import *
def verify():
    tab=pd.read_csv(O/'casi_F.csv.gz',dtype={'h':str},float_precision='round_trip')
    b=pd.read_csv(O/'bande_F.csv',dtype={'h':str},float_precision='round_trip')
    dates=[];res=[];summ=[]
    for m in M:
        days,names,cl,op,vol=dati(m)
        samples=tab[(tab.market==m)&(tab.scope=='Piano')]
        for cut in ['2024-06-14','2025-06-30','2026-10-30']:
            n=days.searchsorted(pd.Timestamp(cut),side='right')
            t=samples[(samples.h=='5')&(samples.date<=cut)].copy()
            i=days.get_indexer(pd.to_datetime(t.date));j=names.get_indexer(t.ticker)
            u=take(returns(cl[:n]),i,j)
            alt=cl.copy();alt[n:]=1e8
            np.testing.assert_array_equal(u,take(returns(alt),i,j))
            z=process(u)
            err=np.nanmax(abs(z.to_numpy()-t[z.columns].to_numpy()))
            assert err<1.e-10
            dates.append(dict(market=m,cut=cut,n=len(t),error=err))
        for h,g in samples.groupby('h'):
            assert len(g)==78 and g.mo.nunique()==39
            for key in ['exp7_netta','exp7_pura','exp7_D_netta','exp7_D_pura']:
                p=g[key]>0;ok=(g.trend*g.ret>0)
                hit=(np.sign(g[key])*g.trend*g.ret>0)
                delta=ok[p].mean()-ok[~p].mean()
                q=b[(b.market==m)&(b.scope=='Piano')&(b.h==h)&(b.block==6)&(b.model==key)].iloc[0]
                assert abs(delta-q.delta)<1.e-12 and abs(hit.mean()-q.strict_hit)<1.e-12
                res.append(dict(market=m,h=h,model=key,n=len(g),nplus=p.sum(),nminus=(~p).sum(),plus_cont=ok[p].sum(),minus_cont=ok[~p].sum(),hit=hit.sum(),always=(g.ret>0).sum(),trend=ok.sum(),drop=(g.ret<0).sum(),correct_drop=(hit&(g.ret<0)).sum(),false_alarm=((~hit)&(g.ret>0)).sum(),zero=(g.ret==0).sum()))
                # stesso mese e stessa coppia con segni diversi, controllo descrittivo
                dif=[];leave=[]
                for mo,w in g.groupby('mo'):
                    if (w[key]>0).nunique()==2:
                        dif.append(int(w.loc[w[key]>0,'cont'].iloc[0])-int(w.loc[w[key]<0,'cont'].iloc[0]))
                    sel=g.mo!=mo
                    leave.append(ok[p&sel].mean()-ok[~p&sel].mean())
                summ.append(dict(market=m,h=h,model=key,split=len(dif),favor=sum(np.array(dif)==1),against=sum(np.array(dif)==-1),ties=sum(np.array(dif)==0),worst=min(leave),best=max(leave)))
    save(pd.DataFrame(dates),'verifica_F.csv');save(pd.DataFrame(res),'conteggi.csv');save(pd.DataFrame(summ),'stesso_mese.csv')
    print(pd.DataFrame(res).query("h=='M'").to_string(index=False))
    print(pd.DataFrame(summ).query("h=='M'").to_string(index=False))
if __name__=='__main__':verify()
