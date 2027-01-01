"""X6. Funzioni usate sia sui percorsi nulli sia sugli ETF."""
from logit import *
P6,Q6=Path('esiti6'),Path('privati6')
for path in [P6,Q6]:path.mkdir(exist_ok=True)
assert __debug__
names=['verso','saldo','anno','triennio','mom21','continuita','volume','estero']
def score(x):
    return pd.DataFrame(x)
def locali(r,turn):
    """I differenziali di prezzo includono l'incasso maturato nel giorno."""
    g=score(np.log1p(r))
    freq=score(np.sign(r)).shift(21).rolling(231,min_periods=200).mean().to_numpy()
    a=score(turn).rolling(5).mean()
    b=score(turn).shift(5).rolling(21).mean()
    z=(a/b).where((a>0)&(b>0))
    return np.expm1(g.rolling(21).sum().to_numpy()),freq,np.expm1(g.rolling(5).sum().to_numpy())*np.log(z.to_numpy())
def estero(r,lag):
    # lag[t] contiene il differenziale della data t-1, niente riempimento.
    assert lag.shape==(len(r),9)
    panel=score(r);z=np.zeros_like(r);ok=np.ones(r.shape,bool)
    for x in lag.T: # solo 9 settori
        c=panel.rolling(126,min_periods=80).corr(pd.Series(x)).shift(1).to_numpy()
        v=c*x[:,None];ok&=np.isfinite(v);z+=np.nan_to_num(v)
    return np.where(ok,z/9,np.nan)
def prepara(up,down,anno,lungo,local,foreign):
    p=up+down
    v=np.isfinite(p)&(p>0)
    v&=(v.sum(1)>=10)[:,None]
    assert (p[v]<=1+1e-10).all()
    high=code(p,v)[2]
    return v,high,dict(zip(names,[np.divide(up,p,out=np.full_like(p,np.nan),where=v),up-down,anno,lungo,*local,foreign],strict=True))
def gruppi(v,hi,x,y):
    # Le esclusioni per un esito mancante riguardano tutta la data.
    before=v&np.isfinite(x)
    ready=(~v|np.isfinite(y)).all(1)&(before.sum(1)>=10)&((hi&before).sum(1)>=2)
    u=before&ready[:,None]
    return u,u&hi
def pnl(x,y,g):
    r=rank(x,g);w=np.where(g,r-(1+g.sum(1)[:,None])/2,0.)
    d=np.abs(w).sum(1)
    return np.divide((w*np.where(g,y,0.)).sum(1),d,out=np.full(len(x),np.nan),where=d>0)
def save6(a,file):
    pd.DataFrame(a).to_csv(P6/(file+'.csv'),index=False,float_format='%.12g')
