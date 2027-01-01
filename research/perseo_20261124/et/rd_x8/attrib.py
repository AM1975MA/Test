from analysis import prepare,pct
from core import *
import multiprocessing as mp
import inspect
def zero(task):
    h,ph=task
    src=np.load(P/f'{m}_X7_{h}_c1_{ph:02}.npz')
    b={};rows=[]
    for k in ['Z','F','M','U','R','R2']:
        a=ids if k=='Z' else src[k+'_ids'].astype(ids.dtype)
        if k!='Z':
            y0,o0,*_=normal(a,'c1','Z',0,cap)
            np.testing.assert_array_equal(y0/fx,src[k+'_v'])
            np.testing.assert_array_equal(o0,src[k+'_o'])
        y,o,*_=free(a,'zero','Z',0,cap)
        assert np.all(o['fee']==0)
        err,mc,_=audit0(e,o,0,y,'zero',cap)
        assert err<1e-6 and mc>=-1e-6
        b[k+'_v']=y/fx;b[k+'_o']=o
        net=zv if k=='Z' else src[k+'_v']
        r=np.diff(np.log(net[mo]));gross=np.diff(np.log(b[k+'_v'][mo]))
        rz=np.diff(np.log(zv[mo]));zg=np.diff(np.log(b['Z_v'][mo]))
        for per,ix in [('2022-24',(months>='2022-01')&(months<'2025-01')),('2020-26',months>'')]:
            ex=ix&(rz>=np.log(1.1));ord_=ix&~ex
            d=100*(r-rz)
            rows.append(dict(area=m,H=h,fase=ph,metodo=k,periodo=per,netto=pct(r[ix]),lordo=pct(gross[ix]),
                netto_vs_Z=pct(r[ix])-pct(rz[ix]),lordo_vs_Z=pct(gross[ix])-pct(zg[ix]),
                log_totale=d[ix].sum(),log_ordinari=d[ord_].sum(),log_forti=d[ex].sum(),n_forti=ex.sum()))
    np.savez_compressed(P/f'zero_{m}_{h}_{ph:02}.npz',**b)
    return rows
def funnel(m,h):
    z=pd.read_parquet(P/f'seg_{m}_{h}.parquet')
    a=pd.read_parquet(f'replica6/privati6/{m}_{h}.parquet',columns=['data','j','y','valido'])
    a=a[a.valido]
    valid=a.y.notna().groupby(a.data).all()
    active=z.attivo&z.index.year.isin([2022,2023,2024])&valid.reindex(z.index,fill_value=False)
    d=z.index[active]
    t=a.set_index(['data','j']).y
    v=pd.read_csv('x7/out/scelta.csv').query("area==@m and H==@h and periodo=='2022-24'").iloc[0]
    assert len(d)==v.n
    rows=[]
    for k,col in zip('RFMU',['scelta','freq','mom','media']):
        y=np.stack([t.reindex(pd.MultiIndex.from_arrays([d,z.loc[d,k+str(i)]])).to_numpy() for i in [0,1]],axis=1)
        assert np.isfinite(y).all()
        rows.append(dict(area=m,H=h,metodo=k,n=len(d),IC=v[col],primo_pb=1e4*y[:,0].mean(),secondo_pb=1e4*y[:,1].mean(),coppia_pb=1e4*y.mean()))
    return rows
if __name__=='__main__':
    source=inspect.getsource(tc.markets)
    assert source.count('margine_asta=pad)')==1
    env=dict(vars(tc));env['S']=dict(tc.S,zero=(1,.1,0,0))
    exec(source.replace('margine_asta=pad)','margine_asta=pad,fisso=0)'),env)
    exec(inspect.getsource(tc.audit).replace('1+abs(o','0+abs(o'),env)
    audit0=env['audit'];allrows=[];ff=[]
    for m in ['TR','USA','EU']:
        dt,fx,mo,months,H=prepare(m);cap=round(1e4*fx[0],2)
        e,_,_,names,ids,w,q,normal=tc.markets(m)
        free=env['markets'](m)[-1]
        with np.load(P/f'{m}_X7_5_c1_00.npz') as bb:zv=bb['Z_v']
        with mp.get_context('fork').Pool(4) as pool:
            for rows in pool.imap(zero,[(h,ph) for h in (5,21) for ph in range(h)]):
                allrows+=rows
        for h in (5,21):ff+=funnel(m,h)
        del e,normal,free
        print(m,'ok',flush=True)
    results=pd.DataFrame(allrows)
    results.to_csv(P/'zero.csv',index=False,float_format='%.14g')
    assert np.abs(results.log_ordinari+results.log_forti-results.log_totale).max()<1.e-9
    g=results.drop(columns='fase').groupby(['area','H','metodo','periodo'])
    med=g.median().reset_index()
    med[['log_totale','log_ordinari','log_forti']]=g[['log_totale','log_ordinari','log_forti']].mean().to_numpy()
    save(med,'zero')
    save(pd.DataFrame(ff).merge(med.query("periodo=='2022-24'"),on=['area','H','metodo']),'passaggi')
