"""TC12V,D,Z. Dal percorso Z alle due previsioni con stato residuo."""
from rientri import *
from sklearn.linear_model import Ridge
inputs=['peso','F','z21','amp','volZ','dF','dMom','dVol']
scs=('c1','c2')
def load(m):
    e,d,ix,j,w,q,fx,cap,mo,months,base,sim,plan=pack(m)
    with np.load(f'data/fonte/Perseo_F29/frozen/corrette/{m}.npz') as raw:
        t=pd.DatetimeIndex(raw['dates']).get_indexer(d);assert t.min()>=0 and np.all(np.diff(t)==1)
        close=raw['close'][t]
    cr=np.where((close[1:]>0)&(close[:-1]>0),(close[1:]+e['div'][1:])/close[:-1]-1,np.nan)
    lr=pd.DataFrame(np.vstack([cr[0]*np.nan,np.log1p(np.clip(cr,-.4,.4))]))
    rr=np.pad(np.nan_to_num(np.expm1(lr.rolling(5,min_periods=4).sum().values)),((0,0),(0,2)))
    x=pd.read_parquet('p10/caratteristiche.parquet',columns=['data','area','rialzi','etf5']).query('area==@m').reset_index(drop=True)
    assert np.array_equal(d,x.data)
    z={sc:(base['2024_'+sc+'_Z']/fx,base['2024_'+sc+'_Z_ordini']) for sc in S}
    def path(ids,sc,end=None):
        v,o=sim(ids,sc,end=end)
        return v/fx[:len(v)],o
    def state(pair,t):
        # Cassa disponibile e posizioni dopo gli ordini fino alla chiusura t.
        v,o=pair
        assert t-ix<len(v)
        a=o[o['day']<=t]
        cash=cap-np.sum(a['qty']*a['price']+a['fee'])
        hold=np.bincount(a['id'],a['qty'],minlength=len(close[0]))
        val=hold*np.nan_to_num(close[t])
        if np.any((hold>0)&(val<=0)):val=np.where(val>0,val,hold*e['op'][t])
        den=val.sum()+cash
        assert den>0 and cash> -1.e-6
        return np.r_[cash,val]/den
    def dyn(h,k,a,paths):
        t=h+k;alt=a[k]
        vals=[]
        for sc in scs:
            y,o=paths[sc];v,oz=z[sc];b=state((y,o),t);bz=state((v,oz),t)
            drift=1.e4*(y[t-ix]/y[h+1-ix]-v[t-ix]/v[h+1-ix])
            vals.append([b[0]-bz[0],.5*np.abs(b-bz).sum(),drift])
        vals=np.array(vals);avg=vals.mean(0)
        return dict(passo=k,f_now=x.rialzi[t],forza=x.etf5[t],vantaggio=x.etf5[t]-rr[t,alt]@w[t],
           cash=avg[0],distanza=avg[1],residuo=avg[2],distanza2=vals[1,1],residuo2=vals[1,2],segnale=d[t])
    def score(paths,h,b):
        # Confronto in pb su identico capitale di inizio su ciascuno scenario.
        strong=z['c1'][0][b-ix]/z['c1'][0][h+1-ix]>=1.1
        def payoff(sc):
            y=paths[sc][0];v=z[sc][0]
            def diff(t):return 1e4*(y[t-ix]-v[t-ix])/v[h+1-ix]
            now=diff(b);end=diff(b+5) if b+5<len(d) else now
            return now,end,end+min(now,0)*int(strong)
        gains=np.array([payoff(sc) for sc in scs])
        return dict(picco=int(strong),netto=gains[:,1].mean(),valore=gains[:,2].mean(),minimo=gains[:,2].min(),
          c1=gains[0,0],c2=gains[1,0],post1=gains[0,1],post2=gains[1,1],completo=int(b+5<len(d)))
    return e,d,ix,j,w,q,fx,cap,mo,months,z,plan,path,dyn,score
def samples(m):
    e,d,ix,j,w,q,fx,cap,mo,months,z,plan,path,dyn,score=load(m)
    out=[];extra=[];mm=mo[9:];calendar=dict(zip(mm[:-1]-1,mm[1:]))
    for train in [1,0]:
        table=pd.read_parquet('p11/'+m+('_tr.parquet' if train else '_te.parquet'))
        for rec in table.query('ok==1 and eta==0').to_dict('records'):
            h=rec['h'];b=h+22 if train else calendar[h];a=plan(h,b,0,rec['azione'])
            assert rec['stima']==d[h] and a is not None
            if train and b+10>=len(d):continue
            u={k:rec[k] for k in ['area','mese','h','stima','azione']+inputs}
            u.update(train=train,fine=d[b],ammesso=d[b+10] if train else None)
            cases={};full=None
            for n in (5,10,15,20,21):
                ids=j.copy();l=min(len(a),n);ids[h:h+l]=a[:l]
                paths={sc:path(ids,sc,min(len(d)-1,b+5)) for sc in scs}
                for sc,(y,o) in paths.items():np.testing.assert_array_equal(y[:h+2-ix],z[sc][0][:h+2-ix])
                cases[n]=score(paths,h,b)
                out.append(dict(**u,durata=n,effettiva=l,**cases[n]))
                if n==21:
                    full=paths
                    check=cases[n]['c1']
                    if len(a)>21:
                        ids[h:b-1]=a
                        y,_=path(ids,'c1',min(len(d)-1,b+5))
                        check=1.e4*(y[b-ix]-z['c1'][0][b-ix])/z['c1'][0][h+1-ix]
                    np.testing.assert_allclose(check,rec['delta'],atol=1.e-7)
                    out[-1]['scarto_mese_TC11']=check-rec['delta']
            for k in [5,10,15]:
                u2=dyn(h,k,a,full)
                assert u2['segnale']<d[b]
                extra.append(dict(**u,**u2,**{'attesa_'+col:cases[k+5][col]-cases[k][col] for col in ['netto','valore','c1','c2']}))
    for k,data in [('origini',out),('ritorni',extra)]:
        pd.DataFrame(data).to_parquet(P/(m+'_'+k+'.parquet'),index=False)
    print(m,len(out),len(extra),flush=True)
if __name__=='__main__' and 'origini' in sys.argv:
    with ProcessPoolExecutor(3) as pool:list(pool.map(samples,areas))
