"""Esiti controfattuali da UNICA, senza confondere le storie delle alternative."""
from engine import *
def branch(m):
    models,h,ref,fills=load_market(m);pk,t=models['UNICA']
    d=pk.days;n=len(d);zero=np.zeros(n,int)
    features=rd('et177/features.csv.gz')
    w=features[features.m==m]
    ids=d.get_indexer(w.date);assert ids.min()>=0 and len(set(ids))==len(ids)
    snaps={i:None for i in ids}
    base=run(pk,t,zero,observe=snaps);books=base['book'];u=books['ledger']
    old=ref.query("arm=='UNICA' & scenario=='base'").set_index('date')
    assert old.index.equals(d) and np.max(abs(old.nav-base['nav']))<1.e-7
    cal=pk.plans.index;actions=[];audit=[];events=[]
    comp=rd('et177/isolated.csv').query('m==@m').set_index('date')
    qs=base['q'];checks=[]
    for r,l in zip(w.itertuples(),ids):
        i=cal.get_loc(pd.Timestamp(r.plan))
        assert cal[i]<=d[l] and r.a==pk.plans.a.iloc[i] and r.b==pk.plans.b.iloc[i]
        end=d.get_loc(cal[i+1]) if i+1<len(cal) else n-1
        mature=end<n-1;cut=min(end+1,n-1)
        assert l<end and (cal[i+1]>d[l] if mature else True)
        row=dict(m=m,plan=r.plan,date=r.date,renew=str(d[end].date()) if i+1<len(cal) else '',
               end=str(d[cut].date()),mature=mature,days=end-l)
        initial=snaps[l]
        for j in range(5):
            code=zero.copy();code[l:end]=j
            b,tr=run(pk,t,code,snapshot=initial,first=l,limit=cut,original=qs,full=False)
            a=b['ledger']
            assert a[l,0]==u[l,0] and (a[l:cut+1,0]>0).all()
            change=a[cut,0]/u[cut,0]-1
            rlog=np.log(a[cut,0]/u[cut,0])
            assert abs(sum(z['cost_eur'] for z in tr)-c.INITIAL*a[l:cut,5:7].sum())<1.e-7
            if j==0:
                assert np.max(abs(a[l:cut]-u[l:cut]))<1.e-10 and abs(rlog)<1.e-12
            if j==3 and r.date in comp.index:
                err=abs(change-comp.loc[r.date,'gain_next'])
                assert err<1.e-10
                checks.append(err)
            if j==4:
                assert (a[l:end,1]==0).all()
            row['v'+str(j)]=rlog
            row['early'+str(j)]=np.log(a[end,0]/u[end,0])
            row['orders'+str(j)]=len(tr)
            row['fees'+str(j)]=c.INITIAL*a[l:cut,5:7].sum()
            row['stops'+str(j)]=int(a[l:end,8].sum())
            row['reentries'+str(j)]=int(b['risk_trace'][l:cut,5].sum())
            row['blocked'+str(j)]=int(a[l:cut,11].sum())
            for z in tr:
                events.append(dict(m=m,date=r.date,action=j,exec_date=str(d[z['index']].date()),
                    kind=z['kind'],ticker=z['ticker'],side='BUY' if z['signed_notional_eur']>0 else 'SELL'))
            if r.date>='2024-01-01' and len(audit)<5:
                full=run(pk,t,code)
                err=float(np.max(abs(full['book']['ledger'][l:cut]-a[l:cut])))
                assert err<1.e-10 and abs(a[cut,0]*c.INITIAL-full['nav'].iloc[cut])<1.e-7
                audit.append(dict(m=m,date=r.date,action=j,err=err,last=cut))
        actions.append(row)
    assert len(checks)==len(comp) and len(audit)==5 and len(actions)==len(w)
    save(actions,'branches_'+m+'.csv');save(events,'orders_local_'+m+'.csv.gz')
    save(audit,'audit_'+m+'.csv')
    save([dict(m=m,n=len(w),scenarios=len(actions)*5,all_control=len(w),old=len(checks),err=max(checks))],'verify_'+m+'.csv')
    print(m,len(w),len(checks),max(checks),len(events),flush=True)
if __name__=='__main__':branch(sys.argv[1])
