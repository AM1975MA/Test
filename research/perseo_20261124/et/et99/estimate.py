"""ET99-101. Calibrate prior probabilities only on matured observations for each role."""
import sys,gzip
from pathlib import Path
import numpy as np,pandas as pd
H=Path(__file__).resolve().parent
P=H.parent;O=H/'out';O.mkdir(exist_ok=True)
sys.path.insert(0,str(P/'et90'))
import predict as old
from predict import z,M,ID,K,quarter,previous
MOD=['raw','freq','cal'];CL=['up','mid','down'];ROLES=['held','alt']
def read(n):
    return pd.read_csv(O/(n+'.csv'),float_precision='round_trip')
def write(data,n):
    pd.DataFrame(data).to_csv(O/(n+'.csv'),index=False,float_format='%.17g')
def pack(v,n):
    b=gzip.compress(v.to_csv(index=False,float_format='%.17g').encode(),compresslevel=6,mtime=0)
    if len(b)>350000:
        h=len(v)//2;pack(v.iloc[:h],n+'_a');pack(v.iloc[h:],n+'_b')
    else:(O/(n+'.csv.gz')).write_bytes(b)
def unpack(n):
    return pd.concat([pd.read_csv(x,float_precision='round_trip') for x in sorted(O.glob(n+'*.csv.gz'))],ignore_index=True)
def source():
    f=old.read('predictions').assign(role='held')
    a=old.unpack('top10')
    a=a[~a.set_index(ID).index.isin(f.set_index(ID).index)].assign(role='alt',slot=-1)
    data=pd.concat([f,a],ignore_index=True)
    data['raw_up']=data.p_up_extended;data['raw_down']=data.p_down_extended
    data['raw_mid']=1-data.raw_up-data.raw_down
    v=data[ID+['month','position','role','slot','ok','fallback_high','raw_up','raw_mid','raw_down']]
    v=v.merge(old.read('clock')[K+['cut','last_price','latest_plan','latest_train','fallback']],on=K,validate='m:1')
    assert len(f)==348 and not v.duplicated(ID).any() and (v.latest_train<v.cut).all()
    assert (v.last_price<v.date).all() and (v.latest_plan<v.date).all()
    return v
def labels(db):
    rows=[]
    for t in db.values():
        if not t.fit or not isinstance(t.end,str):continue
        mu=np.median(t.y[t.V]);names=list(t.ix[:10])
        for role,tk,y in [('held',t.selected,t.held),('alt',names,t.y[:10])]:
            for a,b in zip(tk,y):
                if role=='alt' and a in t.selected:continue
                if np.isfinite(b):rows.append([t.m,t.dt,a,t.end,role,b,mu,b-mu])
    return pd.DataFrame(rows,columns=ID+['end','role','ret','median','gap'])
def classes(y):
    return np.column_stack([y>=.05,abs(y)<.05,y<=-.05]).astype(float)
def stats(y,w):
    c=classes(y)*w[:,None]
    return np.array([c.sum(0),np.maximum(y,0)@c,np.maximum(-y,0)@c])
def monthly_stats(db):
    rows=[]
    for t in db.values():
        if t.fit and isinstance(t.end,str):
            y=t.y[t.V];y=y-np.median(y)
            rows.append((t.m,t.end,stats(y,np.ones(len(y))/len(y))))
    return rows
def model(train,global_stats,m,q,role):
    f=train.loc[(train.market==m)&(train.end<q)&(train.role==role)].copy()
    assert len(f) and (f.date<f.end).all() and (f.end<q).all()
    hist=np.sum([data for a,e,data in global_stats if a==m and e<q],axis=0)
    prior=np.divide(hist[1:],hist[0],out=np.zeros((2,3)),where=hist[0]>0)
    w=1/f.groupby('date').ticker.transform('size').to_numpy()
    a=stats(f.gap.to_numpy(),w)
    severity=(a[1:]+2*prior)/(a[0]+2)
    freq=a[0]/a[0].sum()
    sub=f.dropna(subset=['raw_up','raw_mid','raw_down'])
    n=sub.date.nunique()
    obs=np.zeros(3);est=np.zeros(3);ratio=np.ones(3)
    if n:
        wt=1/sub.groupby('date').ticker.transform('size').to_numpy()/n
        obs=wt@classes(sub.gap.to_numpy())
        est=wt@sub[['raw_up','raw_mid','raw_down']].to_numpy()
        ratio=1+(np.divide(obs,est,out=np.ones(3),where=est>0)-1)*n/(n+12)
    out=dict(market=m,cut=q,role=role,last=f.end.max(),n=n,months=f.date.nunique(),n_rows=len(f))
    for label,vec in zip(['factor','obs','est','freq','gain','loss','count'],[ratio,obs,est,freq,*severity,a[0]]):
        for j,k in enumerate(CL):out[label+'_'+k]=vec[j]
    return out
def emit(v,pars):
    x=v.merge(pars,on=['market','cut','role'],validate='m:1')
    assert (x['last']<x.cut).all() and (x.cut<=x.date).all()
    adj=x[['raw_'+j for j in CL]].to_numpy()*x[['factor_'+j for j in CL]].to_numpy()
    x[['cal_'+j for j in CL]]=adj/adj.sum(1,keepdims=True)
    fields=[]
    for h in MOD:
        cols=[h+'_'+j for j in CL]
        prob=x[cols].to_numpy()
        assert np.allclose(prob[x.ok].sum(1),1) and np.nanmin(prob)>=0
        for sign in ['gain','loss']:
            x[h+'_'+sign]=(prob*x[[sign+'_'+j for j in CL]].to_numpy()).sum(1)
        x[h+'_tail']=prob[:,0]*x.gain_up
        x[h+'_mean']=x[h+'_gain']-x[h+'_loss']
        fields+=cols+[h+'_'+j for j in ['gain','loss','tail','mean']]
    return x[list(v.columns.drop(['raw_up','raw_mid','raw_down']))+['last','n']+fields].copy()
def decisions(v,all_candidates=False):
    s=old.read('swaps')
    a=pd.read_csv(P/'et83/out/events.csv',usecols=K+['action','veto','raw','gate'],float_precision='round_trip')
    if all_candidates:
        e=pd.read_csv(P/'et83/out/events.csv',usecols=K+['month','old','challenger','weight','cost','eligible','gate'],float_precision='round_trip')
        s=e[e.eligible].drop(columns='eligible')
    s=s.merge(a.loc[a.gate|all_candidates,K+['action','veto','raw']].rename(columns={'raw':'ridge_gross'}),on=K,validate='1:1')
    for role,side in zip(ROLES,['old','challenger']):
        f=v[v.role==role].set_index(ID)
        c=['ok']+[j+'_'+k for j in MOD for k in ['up','gain','loss','tail','mean']]
        s=s.merge(f[c].add_prefix(role+'_').reset_index().rename(columns={'ticker':side}),on=K+[side],validate='1:1')
    assert len(s)==(154 if all_candidates else 55) and not s.veto.any() and (s.action>0).all()
    if not all_candidates:assert np.allclose(s.held_raw_up,s.old_p) and np.allclose(s.alt_raw_up,s.new_p)
    for h in MOD:
        g=h+'_gross';b=h+'_net'
        s[g]=s.weight*(s['alt_'+h+'_mean']-s['held_'+h+'_mean'])
        s[b]=s[g]-s.cost
        s[h+'_go']=s[b].gt(1e-12)&s.held_ok&s.alt_ok
    for term,src in [('acquired','alt_cal_gain'),('avoided','held_cal_loss'),('sacrificed','held_cal_gain'),
                     ('assumed','alt_cal_loss'),('sacrificed_tail','held_cal_tail')]:
        s[term]=s.weight*s[src]
    assert np.allclose(s.cal_net,s.acquired+s.avoided-s.sacrificed-s.assumed-s.cost)
    return s
def main():
    v=source()
    db,_=z.panel()
    past=labels(db).merge(v[ID+['raw_up','raw_mid','raw_down']],on=ID,how='left',validate='1:1')
    hist=monthly_stats(db);records=[]
    for m in M:
        for q in sorted(v.loc[v.market==m,'cut'].unique()):
            for role in ROLES:
                fit=model(past,hist,m,q,role)
                first=model(past[past.end<q],[h for h in hist if h[1]<q],m,q,role)
                assert first==fit
                records.append(fit)
    params=pd.DataFrame(records);x=emit(v,params)
    d=decisions(x)
    write(params,'params');write(x[x.role=='held'],'held');pack(x[x.role=='alt'],'alternatives')
    write(d,'decisions')
    extra=decisions(x,True)
    checkcols=list(extra.columns)
    pd.testing.assert_frame_equal(extra[extra.gate].reset_index(drop=True),d[checkcols].reset_index(drop=True))
    write(extra,'wider')
    print(d.groupby('market')[['gate','cal_go','raw_go','freq_go']].sum())
if __name__=='__main__':main()
