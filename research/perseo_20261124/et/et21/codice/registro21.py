"""Esempio privato da sole barre antecedenti. Non si collega a broker o a servizi esterni."""
import json,argparse
from osserva import calcola,digest
from movimento import *
from diagnosi import coherent
def record(x,date):
    if x.isna().any().loc[['date','market','slot','ticker']].any() or x.groupby('slot').size().tolist()!=[105,105]:raise ValueError('Servono esattamente due serie di 105 date')
    x=x.copy();x.date=pd.to_datetime(x.date)
    x=x.sort_values(['slot','date'])
    if not np.array_equal(*[g.date.to_numpy() for _,g in x.groupby('slot')]):raise ValueError('Date diverse')
    old=calcola(x,date)
    cl=x.close.to_numpy(dtype=float).reshape(2,105)
    W=np.diff(np.log(np.where(cl>0,cl,np.nan)),axis=1)
    t,u,w,ch=past_features(W)
    prev=pd.DataFrame(old['series'])
    np.testing.assert_allclose(t.D.to_numpy(),prev.D.to_numpy(dtype=float),atol=2e-10,rtol=0,equal_nan=True)
    t['step_deg']=np.degrees(t.angle);t['mean_deg']=np.degrees(np.arctan2(t.muSin,t.muCos))
    old['analysis']='ET21';old['common_ET20']=old.pop('common')
    old['phase']=json.loads(t[['r1','r3','r10','rforza','renergia','stability','persistence','irregular','drift','energy','step_deg','mean_deg','dsmooth']].to_json(orient='records',double_precision=15))
    d=u[:,1:]*u[:,:-1].conj()
    for name,val in [('phase_coherence',coherent(*u)),('rotation_coherence',coherent(*d))]:
        old[name]=val if np.isfinite(val) else None
    return old
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('csv');parser.add_argument('date');parser.add_argument('output')
    args=parser.parse_args()
    x=pd.read_csv(args.csv,float_precision='round_trip')
    value=record(x,args.date);value['sha256_input']=digest(args.csv)
    value['sha256_code']={str(p):digest(p) for p in sorted(Path('codice').glob('*')) if p.suffix in ('.py','.cpp')}
    with open(args.output,'x',encoding='utf-8') as f:json.dump(value,f,ensure_ascii=False,indent=2,allow_nan=False)
if __name__=='__main__':main()
