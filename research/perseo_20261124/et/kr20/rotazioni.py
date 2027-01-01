"""Recompute the account for each shift / single omission. Shift only between valid months."""
from simula import D,O,S,save,tc,schedule,np,pd,ProcessPoolExecutor
def one(m):
    e,d,ix,names,j,w,q,run=tc.markets(m)
    dates=d[ix:];fx=tc.rates(m,dates);cap=round(10000*fx[0],2)
    a=pd.read_csv(D/'azioni.csv').query("area==@m").reset_index(drop=True)
    b=pd.read_csv(D/'azioni_e.csv').query("area==@m").reset_index(drop=True)
    f=a.merge(b,on=['area','mese','h','stop','Base'],validate='one_to_one')
    valid=pd.read_parquet(D/'mesi.parquet').query("area==@m").segnale.notna().to_numpy()
    keys=[key for key in f.columns[5:] if f[key].any()]
    cache={};rows=[]
    mo=np.r_[f.h.to_numpy()+1-ix,len(dates)-1]
    ref=np.load('p09/'+m+'_conti.npz')['2024_c1_Z']/fx
    mask=(np.diff(np.log(ref[mo]))>=np.log(1.1))
    def calc(k,decision):
        temp=f.copy();temp[k]=decision
        x=schedule(d,temp,k)
        if x.tobytes() not in cache:
            q['test']=q['Z']*x[:,None]
            y,o,*_=run(j,'c1','test',ix,cap)
            err,mc,_=tc.audit(e,o,ix,y,'c1',cap)
            nav=y/fx;z=nav[mo[0]:];r=np.diff(np.log(nav[mo]))
            cache[x.tobytes()]=dict(saldo_eur=z[-1],calo_pct=100*(z/np.maximum.accumulate(z)-1).min(),
             ordinari_pct=100*np.expm1(r[~mask].sum()),forti_pct=100*np.expm1(r[mask].sum()) if mask.any() else np.nan)
        return cache[x.tobytes()]
    for k in keys:
        v=f[k].to_numpy(bool);assert not v[~valid].any()
        for i in range(valid.sum()):
            h=v.copy();h[valid]=np.roll(h[valid],i)
            rows.append(dict(area=m,regola=k,spostamento=i,omesso='',**calc(k,h)))
        if k in ['Veto','Veto5','VetoF','VetoF5','Doppio','Doppio5','Anomalia','Anomalia5','Diretto']:
            for i in np.flatnonzero(v):
                h=v.copy();h[i]=False
                rows.append(dict(area=m,regola=k,spostamento=-1,omesso=f.mese.iloc[i],**calc(k,h)))
    return rows
if __name__=='__main__':
    with ProcessPoolExecutor(max_workers=3) as pool:
        a=pd.DataFrame([r for data in pool.map(one,tc.AREAS) for r in data])
    save(a,'traslazioni')
    print(len(a),flush=True)
