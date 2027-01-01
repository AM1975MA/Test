from base import *
import multiprocessing as mp
def one(key):
    h,ph,sc=key
    lag=tc.S[sc][0]
    with np.load(P/f'alt_EU_{h}_{sc}_{ph:02d}.npz') as ff:
        z,y,on=ff['Z_v'],ff['L_v'],ff['L_on']
    t=signals[signals.h==h]
    sub=t[t.t%h==ph]
    q=[];rr=[]
    for j in np.flatnonzero(strong):
        a,b=mo[j:j+2]
        gx=y[b]-y[a];gz=z[b]-z[a]
        av=100*(gx-gz)/y[a];base=100*gz*(1/y[a]-1/z[a])
        assert abs(av+base-100*(gx/y[a]-gz/z[a]))<1e-8
        q.append(dict(H=h,scenario=sc,fase=ph,mese=m0[j],giorni=on[a:b].sum(),base_Z=z[a],base_L=y[a],guadagno_Z=gz,guadagno_L=gx,
            delta_euro=gx-gz,impatto_euro_pp=av,impatto_base_pp=base,differenza_pp=av+base))
    def measure(v):
        r=np.diff(np.log(v[mo]));return [100*np.expm1(r[g].sum()) for g in (period,period&~strong,strong)]
    zb=np.array(measure(z))
    for exclude in ['nessuno']+sorted(set(t.mese)):
        target=sub[sub.mese!=exclude]
        a=plan(u,target[['t','j']].values.tolist(),h)
        if exclude=='nessuno':
            yy,oo,*_=u.run(a,sc,'Z',0,u.cap)
            np.testing.assert_array_equal((yy/u.fx)[:end+1],y[:end+1])
        elif len(target)<len(sub):
            yy,oo,*_=u.run(a,sc,'Z',0,u.cap)
        else:
            yy=y*u.fx;oo=None
        if oo is not None:tc.audit(u.e,oo,0,yy,sc,u.cap)
        r,ord_,f=measure(yy/u.fx)-zb
        rr.append(dict(H=h,scenario=sc,fase=ph,escluso=exclude,interventi=len(target),vs_Z=r,ordinari_vs_Z=ord_,forti_vs_Z=f,meglio=int(r>1.e-8)))
    return q,rr
if __name__=='__main__':
    u=market('EU');mo=u.mo;m0=u.months;period=(m0>='2022-01')&(m0<'2025-01')
    end=mo[np.where(period)[0][-1]+1]
    with np.load('p09/EU_conti.npz') as bb:strong=period&(np.diff(np.log(bb['2020_c1_Z'][mo]))>=np.log(1.10))
    signals=pd.read_parquet(P/'alt_scelte_EU.parquet').query("costo=='c' and regola=='L' and date<'2025-01-01'").copy()
    signals['mese']=signals.date.dt.strftime('%Y-%m')
    q=[];r=[]
    with mp.get_context('fork').Pool(4) as pool:
        for x,y in pool.imap(one,[(h,ph,sc) for h in (5,21) for ph in range(h) for sc in ['c1','c2']]):
            q+=x;r+=y
    q=pd.DataFrame(q);r=pd.DataFrame(r)
    q.to_csv(P/'euro.csv',index=False,float_format='%.14g')
    r.to_csv(P/'esclusioni.csv',index=False,float_format='%.14g')
    a=q.groupby(['H','scenario','mese']).agg(giorni_max=('giorni','max'),base_Z=('base_Z','first'),base_L=('base_L','median'),guadagno_Z=('guadagno_Z','first'),guadagno_L=('guadagno_L','median'),euro=('delta_euro','median'),euro_migliori=('delta_euro',lambda x:(x>1e-8).sum()),impatto_guadagno_pp=('impatto_euro_pp','mean'),impatto_base_pp=('impatto_base_pp','mean'),media_delta_pp=('differenza_pp','mean'),mediana_delta_pp=('differenza_pp','median')).reset_index()
    b=r.groupby(['H','scenario','escluso']).agg(vs_Z=('vs_Z','median'),ord=('ordinari_vs_Z','median'),forti=('forti_vs_Z','median'),migliori=('meglio','sum')).reset_index()
    save(a,'euro');save(b,'esclusioni')
    print(a.round(4).to_string(index=False))
    print(b.round(3).to_string(index=False))
