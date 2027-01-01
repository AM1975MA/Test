"""Simulazioni a svolgimento continuo e riconciliazione di ordini e saldi."""
from base import *
import multiprocessing as mp,hashlib
def run(task):
    h,ph,sc=task
    subset=s[(s.h==h)&(s.costo==sc[0])&((s.t%h)==ph)&(s.t<len(u.d)-2)]
    lag,frac,bp,_=tc.S[sc]; rows=[];data={}
    with np.load(f'../private8/{m}_X7_{h}_{sc}_{ph:02}.npz') as prev:prior=prev['R2_ids'].astype(u.j.dtype)
    prior[u.d.year<2022]=u.j[u.d.year<2022]
    base=u.j; cache={}
    for k in (['Z','D','L'] if alt else ['Z','R2']+methods):
        events=subset.loc[subset.regola==k,['t','j']].values.tolist()
        ids=(base if k=='Z' else prior if k=='R2' else plan(u,events,h))
        assert np.array_equal(ids[:,0],base[:,0])
        assert (ids[u.d.year<2022]==base[u.d.year<2022]).all()
        changed=(ids[:,1]!=base[:,1])&u.valid
        sig=np.zeros(len(u.d),bool)
        if k=='R2':
            sig[ph::h]=changed[ph::h]
        elif k!='Z':
            sig[[t for t,j in events]]=True
            assert np.all(changed[sig])
        key=ids.tobytes()
        if k=='Z':y,o=zref[sc]
        elif key in cache:y,o=cache[key]
        else:
            y,o,*_=u.run(ids,sc,'Z',0,u.cap)
            cache[key]=y,o
        err,mc,book=tc.audit(u.e,o,0,y,sc,u.cap)
        if k=='Z':
            np.testing.assert_array_equal(y,zref[sc][0]);np.testing.assert_array_equal(o,zref[sc][1])
        nav=y/u.fx
        equal=np.where(changed)[0]
        if len(equal):np.testing.assert_array_equal(y[:equal[0]+lag+1],zref[sc][0][:equal[0]+lag+1])
        else:np.testing.assert_array_equal(y,zref[sc][0])
        data[k+'_v']=nav;data[k+'_o']=o;data[k+'_ids']=ids.astype('int16')
        data[k+'_on']=np.r_[np.zeros(lag,bool),changed[:-lag]];data[k+'_act']=np.r_[np.zeros(lag,bool),sig[:-lag]]
        if ph==0:data[k+'_book']=book
        rows.append(dict(area=m,H=h,scenario=sc,fase=ph,metodo=k,ordini=len(o),errore=err,cassa_min=mc,cambi=sig.sum(),
            impronta=hashlib.sha256(y.tobytes()+o.tobytes()).hexdigest()))
    np.savez_compressed(P/f'{tag}{m}_{h}_{sc}_{ph:02d}.npz',**data)
    return rows
if __name__=='__main__':
    m=sys.argv[1];u=market(m);rows=[];alt='alt' in sys.argv;tag='alt_' if alt else ''
    s=pd.read_parquet(P/f'{tag}scelte_{m}.parquet')
    zref={}
    with np.load(f'p09/{m}_conti.npz') as z:
        for sc in tc.S:zref[sc]=(z['2020_'+sc+'_Z'],z['2020_'+sc+'_Z_ordini'])
    with mp.get_context('fork').Pool(int(os.getenv('X9_WORKERS','2'))) as pool:
        for i,b in enumerate(pool.imap(run,[(h,ph,sc) for sc in tc.S for h in (5,21) for ph in range(h)])):
            rows+=b
            if (i+1)%26==0:print(m,i+1,flush=True)
    rr=pd.DataFrame(rows)
    rr.to_csv(P/f'{tag}ledger_{m}.csv',index=False,float_format='%.14g')
    assert len(rr)==(312 if alt else 624)
    p=rr[rr.metodo!='Z']
    q=p.groupby('metodo').agg(conti=('ordini','size'),distinti=('impronta','nunique'),scarto=('errore','max'),cassa_min=('cassa_min','min'),ordini=('ordini','sum')).reset_index()
    save(q,tag+'sim_'+m)
