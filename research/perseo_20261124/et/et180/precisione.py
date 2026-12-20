"""Genera gli ordini con 17 cifre e controlla i dati serializzati contro ET12."""
from conti import *
def controls():
    k=0
    def load_part(prefix):
        f=C.et.read(C.et.R/(prefix+'_fasi.csv.gz')).query("version=='D2' and phase==0").copy()
        f['rule']=pd.Series([(U if r=='UNICA' else 'F0000') if code=='confronto' else ('T0000' if r=='UNICA' else E) for r,code in zip(f.reference,f.code)],index=f.index)
        return pd.concat([f,C.et.read(C.et.R/(prefix+'.csv.gz')).query("version=='D2' and rule=='F7'")])
    ref=load_part('ordini')
    ref=ref[ref.date>=C.et.BEGIN]
    codes=ref.rule.unique().tolist()
    keys=['market','rule','scenario','date','ticker','kind'];cols=keys+['notional','fee']
    def norm(a):return a[cols].sort_values(keys,kind='stable').reset_index(drop=True)
    t=[]
    for m in MARK:
        o=pd.read_csv(HOME/('ordini_'+m+'.csv.gz'),float_precision='round_trip',parse_dates=['date'])
        x=norm(o[o.rule.isin(codes)]);b=norm(ref[ref.market==m])
        pd.testing.assert_frame_equal(x,b,atol=1.e-7,rtol=0.)
        d=abs(x.notional-b.notional).max()
        old=np.abs(np.array([float('%.12g'%v) for v in x.notional])-b.notional)
        t.append(dict(market=m,n=len(b),max_notional=d,max_fee=abs(x.fee-b.fee).max(),old_outside=(old>=1.e-7).sum()))
    print(save(t,'precisione.csv').to_string(index=False))
def regen():
    fixed=[U,E,S,'F7']+[a for a in GRID if a not in [U,E,S]]
    for m in MARK:
        o=pd.concat([pd.read_csv(TEMP/(m+'_'+r+'_orders.csv'),float_precision='round_trip') for r in fixed+W],ignore_index=True)
        save(o,'ordini_'+m+'.csv.gz','%.17g')
if __name__=='__main__':
    if len(sys.argv)>1:regen()
    controls()
