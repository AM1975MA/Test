"""Inject exposure factors only into the split between active, index and cash."""
from motore_kr import tc, D, O, S, signals, calendar, save, np, pd
from concurrent.futures import ProcessPoolExecutor
def scale(c,col='K',low=.75):
    return np.where(c[col].to_numpy()<0,low,1.)
def schedule(d,c,mult):
    x=np.ones(len(d))
    assert len(c)==len(mult) and min(mult)>=0 and max(mult)<=1
    for row,v in zip(c.itertuples(),mult):
        x[row.h:row.stop]=v
    return x
def calc(m):
    s=signals()
    e,d,ix,names,j,w,q,run=tc.markets(m)
    c,orig=calendar(m,d,s)
    dates=d[ix:];fx=tc.rates(m,dates)
    cap=round(10000*fx[0],2)
    a=c.h.iloc[0]+1-ix
    assert dates[a].strftime('%Y-%m')=='2024-07'
    live=schedule(d,c,scale(c))
    mean=live[c.h.iloc[0]:c.stop.iloc[-1]].mean()
    one=np.ones(len(c))
    strategies={'Base':one,'K75':scale(c),'K50':scale(c,low=.5),'Inv75':scale(c,'REV'),
                'Fisso':one*.875,'Media':one*mean,'MetaA':scale(c,'KA'),'MetaB':scale(c,'KB')}
    for k in [5,10]:
        prev,_=calendar(m,d,s,k)
        strategies['Ant'+str(k)]=scale(prev)
    ref=np.load('p09/'+m+'_conti.npz')
    out=[];audit=[];days=[];fills={};placebos=[]
    for base in ['Z','I150']:
        for sc in S:
            tok='2024_'+sc+'_'+base
            for key,scale_m in strategies.items():
                mult=schedule(d,c,scale_m)
                q['test']=q[base]*mult[:,None]
                y,o,logs,_=run(j,sc,'test',ix,cap)
                err,mc,book=tc.audit(e,o,ix,y,sc,cap)
                nav=y/fx
                np.testing.assert_array_equal(y[:a+1],ref[tok][:a+1])
                if key=='Base':
                    np.testing.assert_array_equal(y,ref[tok])
                    np.testing.assert_array_equal(o,ref[tok+'_ordini'])
                tag=dict(area=m,base=base,scenario=sc,regola=key)
                audit.append(dict(**tag,errore=err,min_cassa=mc,ordini_tot=len(o)))
                fills[tok+'_'+key]=o
                orders=o[o['day']>=ix+a]
                t=orders['day'].astype(int)-ix
                fees=orders['fee']/fx[t]
                flow=abs(orders['qty']*orders['price'])/fx[t]
                out.append(dict(**tag,ordini=len(orders),stop=int(orders['stop'].sum()),costi_eur=fees.sum(),
                         volumi_eur=flow.sum(),turnover_annuo_pct=100*np.sum(flow/nav[t])*252/(len(nav)-a-1),
                         investito_pct=100*(book[a+1:,2]/y[a+1:]).mean(),fattore_pct=100*mult[c.h.iloc[0]:c.stop.iloc[-1]].mean(),
                         ridotti=int((scale_m<1).sum()),saldo_eur=nav[-1],inizio_eur=nav[a]))
                daily=pd.DataFrame(dict(**tag,data=dates,nav=nav,attivo=book[:,2]/fx,mult=mult[ix:]))
                days.append(daily)
            if sc=='c1':
                valid=c.K.notna().to_numpy()
                for off in range(valid.sum()):
                    f=scale(c);f[valid]=np.roll(f[valid],off)
                    q['test']=q[base]*schedule(d,c,f)[:,None]
                    y,o,*_=run(j,sc,'test',ix,cap)
                    err,mc,_=tc.audit(e,o,ix,y,sc,cap)
                    nav=y[a:]/fx[a:]
                    placebos.append(dict(area=m,base=base,scarto=off,saldo_eur=nav[-1],dd_pct=100*(nav/np.maximum.accumulate(nav)-1).min()))
                    if off==0:np.testing.assert_array_equal(fills[tok+'_K75'],o)
    pd.concat(days,ignore_index=True).to_parquet(D/(m+'_nav.parquet'),index=False)
    np.savez_compressed(D/(m+'_eseguiti.npz'),**fills)
    print(m,len(out),'conti e',len(placebos),'rotazioni incluso originale',flush=True)
    return out,audit,placebos
if __name__=='__main__':
    with ProcessPoolExecutor(max_workers=3) as pool:
        a=list(pool.map(calc,tc.AREAS))
    for k,name in enumerate(['esecuzione','audit','traslazioni']):
        save([r for b in a for r in b[k]],name)
    t=pd.read_csv(O/'esecuzione.csv')
    print(t.query("scenario=='c1' and regola in ['Base','K75','Inv75','Media','K50']")[['area','base','regola','ridotti','saldo_eur','investito_pct','costi_eur']].round(2).to_string(index=False))
