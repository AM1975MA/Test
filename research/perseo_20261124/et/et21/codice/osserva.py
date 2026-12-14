"""Registro prospettico locale. Non comunica con intermediari. Nessun campo relativo al futuro."""
import json,hashlib,argparse
from fase import *
def digest(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def calcola(x,plan):
    date=pd.Timestamp(plan)
    x=x.copy()
    if list(x)!=['market','slot','ticker','date','open','high','low','close','volume']:raise ValueError('Schema delle barre inatteso')
    if x.market.nunique()!=1 or set(x.slot)!=set('AB') or x.ticker.nunique()!=2:raise ValueError('Attesi due ETF distinti dello stesso mercato')
    x.date=pd.to_datetime(x.date,errors='raise')
    if x.date.isna().any() or (x.date>=date).any():raise ValueError('Tutte le barre devono precedere la decisione')
    if x.duplicated(['slot','date']).any() or x.groupby('slot').ticker.nunique().max()!=1:raise ValueError('Griglia incoerente')
    x=x.sort_values(['slot','date']).groupby('slot').tail(87)
    a=x[x.slot=='A'];b=x[x.slot=='B']
    if len(a)!=87 or not np.array_equal(a.date,b.date):raise ValueError('Servono 87 sedute di calendario comuni anche in caso di lacune')
    o,h,l,c,v=[x[k].to_numpy(dtype=float).reshape(2,87) for k in ['open','high','low','close','volume']]
    with np.errstate(divide='ignore',invalid='ignore'):
        W=np.diff(np.log(np.where(c>0,c,np.nan)),axis=1)
        body=np.log(c/o)[:,1:]
        rs=np.sqrt(np.maximum(np.log(h/o)*np.log(h/c)+np.log(l/o)*np.log(l/c),0))[:,1:]
    valid=(np.isfinite(W).all(1)&((l>0)&(l<=np.minimum(o,c))&(h>=np.maximum(o,c))&(v>0))[:,1:].all(1))
    mean=np.nansum(W[:,-21:],1)/np.maximum(np.isfinite(W[:,-21:]).sum(1),1)
    ok=(np.isfinite(W[:,-21:]).sum(1)>=17)&np.isfinite(W[:,-3:]).all(1)&(abs(mean)>1.e-12)
    p,q=paths(W)
    with np.errstate(invalid='ignore',divide='ignore'):
        if ok.any():t=singolo(p[ok],q[ok])
        else:t=pd.DataFrame(columns=['D','Im','I','Dc','weight'])
    t.index=np.flatnonzero(ok)
    scores0=t[['D','Im','I','Dc','weight']].reindex([0,1])
    if valid.any():
        with np.errstate(invalid='ignore',divide='ignore'):
            m=mult(p[valid],q[valid],'B',1)
            sp,sq=rs_paths(body[valid],rs[valid])
            n=mult(sp,sq,'S',np.sign(mean[valid]))
        u=pd.concat([m,n],axis=1);u.index=np.flatnonzero(valid)
        scores0=scores0.join(u[['B','B_21','B_std','S']])
    else:
        for field in ['B','B_21','B_std','S']:scores0[field]=np.nan
    scores0.loc[~valid,'Dc']=np.nan
    scores0.loc[~ok,:]=np.nan
    scores0['mod_d']=np.hypot(scores0.D.astype(float),scores0.Im.astype(float))
    scores0['margin_deg']=np.degrees(np.arctan2(abs(scores0.D.astype(float)),abs(scores0.Im.astype(float))))
    scores0.loc[scores0.mod_d<=1.e-12,'margin_deg']=np.nan
    scores0['direction']=np.where(ok,np.sign(mean),np.nan)
    scores0['ticker']=[a.ticker.iloc[0],b.ticker.iloc[0]]
    scores0['slot']=['A','B']
    record=dict(market=x.market.iloc[0],plan=str(plan),cutoff=a.date.max().strftime('%Y-%m-%d'),analysis='ET20',series=json.loads(scores0.to_json(orient='records',double_precision=15)))
    def concordance(k):
        val=scores0[k].to_numpy(dtype=float)
        if not np.isfinite(val).all() or np.min(abs(val))<=1.e-12:return 'dato insufficiente'
        if mean[0]*mean[1]<0 and val[0]*val[1]<0:return 'rialzo' if val[0]*mean[0]>0 else 'calo'
        return 'nessuna indicazione comune secondo la regola'
    record['common']={k:concordance(k) for k in ['D','Dc','I','B','S']}
    return record
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('csv');parser.add_argument('date');parser.add_argument('output')
    args=parser.parse_args()
    x=pd.read_csv(args.csv,float_precision='round_trip')
    value=calcola(x,args.date);value['sha256_input']=digest(args.csv)
    value['sha256_code']={str(p):digest(p) for p in [Path('codice')/k for k in ['geometria.py','cubo.cpp','prepara.py','fase.py','osserva.py']]}
    with open(args.output,'x',encoding='utf-8') as f:json.dump(value,f,ensure_ascii=False,indent=2,allow_nan=False)
if __name__=='__main__':main()
