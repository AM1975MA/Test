"""L03 · predisposizione di una prova futura. Nessun recupero di dati, pianificazione o ordine.
Esempio d'uso in AVANTI.md. Rifiuta osservazioni retrodatate e non sovrascrive i file."""
from pathlib import Path
import numpy as np,pandas as pd,sys,hashlib
from freeze import smooth,dec,M,rd,D
def require(cond,text):
    if not cond:raise ValueError(text)
def predict(x,w,res):
    require(w in [0,.5,1] and np.isfinite(res).all() and len(res)==10,'Stato incompleto')
    require(np.isfinite(x).all() and (x>=0).all() and (x<=1).all(),'Probabilità non valida')
    return np.clip(x+w*res[dec(x)],0,1),smooth(x,w,res)
def utc(t):
    x=pd.Timestamp(t)
    require(x.tzinfo is not None,'Specificare il fuso orario')
    return x.tz_convert('UTC')
def digest(f):
    return hashlib.sha256(Path(f).read_bytes()).hexdigest()
def output(df,f):
    df.to_csv(f,mode='x',index=False)
    print(f,digest(f))
def register(p,s,out):
    x=rd(p);y=rd(s)
    require(set(x)==set('market date ticker f7 p down sign asof_utc open_utc'.split()),'Schema del piano')
    require(set(y)==set(['market','cut','last','weight','n','asof_utc']+['d'+str(i) for i in range(10)]),'Schema dello stato')
    require(len(y)==1 and len(x)>1 and not x.isna().any().any(),'Dati incompleti')
    v=y.iloc[0];m=x.market.unique().item();dt=x.date.unique().item()
    require(m in M and m==v.market and dt>'2026-10-31' and len(x)==v.n,'Piano o numerosità')
    require(x.ticker.is_unique and x.f7.isin([True,False]).all() and x.f7.sum()==2,'Universo e titolari')
    cut=str(pd.Period(dt,freq='Q').start_time.date())
    require(v.cut==cut and v['last']<cut<=dt,'Finestra di stima')
    opening=utc(x.open_utc.unique().item());now=pd.Timestamp.now(tz='UTC')
    require(str(opening.date())==dt and utc(v.asof_utc)<=now and x.asof_utc.map(utc).max()<=now<opening,'Registrazione tardiva o incoerente')
    x['A0']=x.p+x.down
    require(x.sign.between(0,1).all() and np.allclose(x.sign*x.A0,x.p,atol=1.e-12,rtol=0),'Segno incoerente')
    x['A1'],x['A2']=predict(x.A0.to_numpy(),v.weight,v[['d'+str(i) for i in range(10)]].to_numpy(dtype=float))
    x['p2']=x.A2*x.sign;x['down2']=x.A2*(1-x.sign)
    x['source_sha256']=digest(p);x['state_sha256']=digest(s)
    now=pd.Timestamp.now(tz='UTC');require(now<opening,'Oltre il termine')
    x['registered_utc']=now.isoformat()
    output(x,out)
def score(p,receipt,t,out):
    require(digest(p)==receipt,'Impronta del piano cambiata')
    x=rd(p);y=rd(t)
    require(set(y)==set('market date ticker end_utc valid relative'.split()),'Schema esiti')
    keys=['market','date','ticker']
    h=x.merge(y,on=keys,how='outer',indicator=True,validate='1:1')
    require(h._merge.eq('both').all() and h.valid.isin([True,False]).all(),'Chiavi o validità')
    require(utc(h.registered_utc.unique().item())<utc(h.open_utc.unique().item())<utc(h.end_utc.unique().item())<=pd.Timestamp.now(tz='UTC'),'Esito immaturo')
    sel=h.valid.eq(True)
    require(sel.any() and np.isfinite(h.relative[sel]).all(),'Rendimento relativo assente')
    rows=[]
    for group,g in [('tutte',h[sel]),('titolari',h[sel & h.f7])]:
        z=g.relative.abs()>=.05
        rows.append(dict(market=x.market.iloc[0],date=x.date.iloc[0],group=group,n=len(g),total=len(x) if group=='tutte' else 2,
                    **{a:np.mean((g[a]-z)**2) for a in ('A0','A1','A2')}))
    output(pd.DataFrame(rows),out)
def test():
    z=rd(D/'forecasts.csv.gz')
    state=rd(D/'training.csv').set_index(['m','cut'])
    prev=rd('et130/lock/residui.csv').set_index(['market','cut'])
    n=0
    for (m,dt),g in z.groupby(['market','date']):
        q=str(pd.Period(dt,freq='Q').start_time.date())
        old,new=predict(g.A0.to_numpy(),state.loc[m,q].weight,prev.loc[m,q].to_numpy())
        require(np.allclose(old,g.A1,atol=1.e-13,rtol=0) and np.allclose(new,g.A2,atol=1.e-13,rtol=0),'Replica L03')
        n+=len(g)
    require(n==55088,'Copertura')
    print(n,'probabilità verificate, nessuna previsione futura emessa')
if __name__=='__main__':
    {'verifica':test,'registra':register,'misura':score}[sys.argv[1]](*sys.argv[2:])
