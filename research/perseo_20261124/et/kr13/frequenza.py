"""Exploratory test for stale monthly decisions after KR16. Truncate at first October opening."""
from simula import tc, D, O, S, signals, calendar, save, np, pd, schedule, scale, ProcessPoolExecutor
def one(m):
    s=signals()
    e,d,ix,names,j,w,q,run=tc.markets(m)
    c,orig=calendar(m,d,s)
    dates=d[ix:];fx=tc.rates(m,dates)
    cap=round(10000*fx[0],2);a=dates.get_loc('2024-07-01');b=dates.get_loc('2026-10-01')
    start=a+ix-1;stop=b+ix-1
    st={'Base':np.ones(len(d)), 'Mensile':schedule(d,c,scale(c))}
    for k in ['Breve','Copertura21','InvBreve']:st[k]=np.ones(len(d))
    for h in range(start,stop):
        t=orig[(orig.h<=h)&(orig.h>=h-20)]
        if len(t):
            st['Copertura21'][h]=scale(t).mean()
            if h-t.h.iloc[-1]<=5:
                st['Breve'][h]=scale(t)[-1]
                st['InvBreve'][h]=scale(t,'REV')[-1]
    ref=pd.read_parquet(D/(m+'_nav.parquet'))
    mo=np.flatnonzero(~dates[a:b+1].to_period('M').duplicated())
    assert len(mo)==28 and mo[-1]==b-a
    z=ref.query("base=='Z' and scenario=='c1' and regola=='Base'").sort_values('data').nav.to_numpy()[a:b+1]
    zret=np.diff(np.log(z[mo]));strong=zret>=np.log(1.1);best=np.argsort(zret)[-3:]
    rows=[];paths={}
    for base in ['Z','I150']:
        for sc in S:
            for k,f in st.items():
                q['test']=q[base]*f[:,None]
                y,o,*_=run(j,sc,'test',ix,cap)
                err,mc,_=tc.audit(e,o,ix,y,sc,cap)
                nav=(y/fx)[a:b+1]
                paths[base+'_'+sc+'_'+k]=nav
                if k in ['Base','Mensile']:
                    rule='Base' if k=='Base' else 'K75'
                    known=ref[(ref.base==base)&(ref.scenario==sc)&(ref.regola==rule)].sort_values('data').nav.to_numpy()[a:b+1]
                    np.testing.assert_array_equal(nav,known)
                trades=o[(o['day']>=ix+a)&(o['day']<ix+b)]
                ret=np.diff(np.log(nav[mo]))
                compound=lambda x:100*np.expm1(x.sum()) if len(x) else np.nan
                rows.append(dict(area=m,base=base,scenario=sc,metodo=k,mesi=len(ret),saldo_eur=nav[-1],totale_pct=compound(ret),
                    dd_pct=100*(nav/np.maximum.accumulate(nav)-1).min(),ordini=len(trades),costi_eur=(trades['fee']/fx[trades['day'].astype(int)-ix]).sum(),
                    migliori3_pct=compound(ret[best]),forti_pct=compound(ret[strong]),ordinari_pct=compound(ret[~strong]),fattore_pct=100*f[start:stop].mean()))
    np.savez_compressed(D/(m+'_frequenza.npz'),**paths)
    return rows
if __name__=='__main__':
    with ProcessPoolExecutor(max_workers=3) as pool:
        a=pd.DataFrame([r for data in pool.map(one,tc.AREAS) for r in data])
    save(a,'frequenza')
    f=a.pivot(index=['area','base','scenario'],columns='metodo',values='saldo_eur')
    print((f.T>f.Base).sum(axis=1))
    print(a.query("base=='Z' and scenario=='c1'").round(2).to_string(index=False))
