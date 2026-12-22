"""Trasferimento USA da ETF a titoli. Avviare dalla radice con python -B stock/pesi.py."""
import sys, io, os
for key in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[key] = "1"
from pathlib import Path
from types import SimpleNamespace
import numpy as np
import pandas as pd
from scipy.special import softmax
import pesi_parametri as par
sys.path.insert(0,"et201")
import pesi201 as ref
md, met = ref.md, ref.met
T = Path("tmpstock")
NOMI = ["UNICA", "UO", "X", "E0414"]
BASE = .055
class model:
    PRE = "log_sigma alert slope5 slope_diff draw volratio market5 marketdraw".split()
    CLASSES = ["down", "flat", "up"]
    BEGIN = pd.Timestamp("2022-01-03")
    @staticmethod
    def predict(x,mu,sd,b):
        v=np.where(np.isfinite(x),np.clip((x-mu)/sd,-4,4),0)
        return softmax(b[0]+v@b[1:],axis=-1)

def params():
    a=pd.read_csv(io.StringIO(par.PARAMETRI),parse_dates=["month"],float_precision="round_trip")
    b=pd.read_csv(io.StringIO(par.STIMA),parse_dates=["month","last_target","last_admission"])
    assert (b.model=="pre").all() and (a.model=="pre").all()
    assert (b.last_target<b.month).all() and (b.last_admission<b.month).all()
    np.testing.assert_array_equal(a.month.unique(),b.month.to_numpy())
    return a.set_index(["month","feature"]), b

# Formule ET182 prices.py
def trail(q):
    # segnali.prepare: solo il periodo operativo, con filtro sui minimi.
    close = pd.DataFrame(q["C"]).where(q["low_observed"])
    vol = np.log(close).diff().rolling(21, min_periods=18).std().shift()
    q["width"] = np.clip(2 * np.sqrt(5) * vol.to_numpy(), .08, .18)
    up = (close > close.shift(5)).shift(1, fill_value=False)
    q["recover"] = (up & (close.shift() > close.shift(2).rolling(10).max())).to_numpy()


def brake(q, params):
    """simula06.signals, input08.data e regressori pre di stima08.features."""
    days = pd.DatetimeIndex(q["dates"])
    cl = pd.DataFrame(q["close"], index=q["calendar"], columns=q["tickers"][:-2])
    log = np.log(cl.where(cl > 0))
    j = cl.columns.get_loc(q["bm"].item())

    def lag(x):
        return x.shift().loc[days].to_numpy()

    def slope(n):
        t = np.arange(n, dtype=float)
        t -= t.mean()
        return lag(sum(x * log.shift(n-1-i) for i, x in enumerate(t)) / (t @ t))

    sigma = lag(log.diff().rolling(63, min_periods=50).std(ddof=1))
    q["sig"] = np.column_stack((sigma, np.zeros((len(days), 2))))
    bm = cl.iloc[:, j]
    alert = ((bm / bm.rolling(63, min_periods=50).max() <= .92) |
             (bm / bm.shift(5) <= .95)).shift(fill_value=False).loc[days].to_numpy()[:, None]
    scale = np.where(sigma > 0, sigma, np.nan)
    b5 = slope(5)
    draw = lag(log - log.rolling(63, min_periods=50).max())
    features = dict(log_sigma=np.log(scale), alert=alert.astype(float), slope5=b5 / scale,
                    slope_diff=(b5 - slope(21)) / scale, draw=draw / scale,
                    volratio=lag(log.diff().rolling(10, min_periods=8).std()) / scale,
                    market5=lag(log.iloc[:, j:j+1].diff(5)), marketdraw=draw[:, j:j+1])
    fields = [np.broadcast_to(features[k], sigma.shape) for k in model.PRE]
    start = days.get_loc(model.BEGIN)
    score = np.full_like(sigma, np.nan)
    months = days.to_period("M")
    for month in months[start:].unique():
        par = params.loc[month.to_timestamp()].loc[["intercept", *model.PRE]]
        mu, sd = par[["center", "scale"]].to_numpy()[1:].T
        rows = months == month
        x = np.stack([f[rows] for f in fields], axis=-1)
        p = model.predict(x, mu, sd, par[model.CLASSES].to_numpy())
        score[rows] = np.where(sigma[rows] > 0, p[..., 0] - p[..., 2], np.nan)
    # et28.core.native: freno giornaliero solo dal 3 gennaio 2022.
    wide = ~alert & np.isfinite(sigma) & ~(score >= .1)
    q["dist"] = np.full_like(q["O"], BASE)
    q["dist"][start:, :-2] = np.where(wide[start:], np.clip(3 * sigma[start:], BASE, .12), BASE)
    return score, alert



def stock_market(data, rk):
    src=np.load("tmp/prices_USA.npz")
    days=pd.DatetimeIndex(data["dates"])
    n=len(days)
    np.testing.assert_array_equal(days.to_numpy(),src["dates"][:n])
    assert days.is_unique and days.is_monotonic_increasing
    names=data["tickers"].astype(str)
    np.testing.assert_array_equal(names,rk["tickers"])
    ticks=np.r_[names, [src["bm"].item()], src["tickers"][-2:]]
    cash=len(ticks)-2
    assert pd.Index(ticks).is_unique
    j=src["tickers"].tolist().index(src["bm"].item())
    ix,cut=(np.ascontiguousarray(rk[k],np.int64) for k in ("ix","cut"))
    assert np.all(np.diff(ix)>0) and (cut==ix-1).all() and ix.min()>=64 and ix.max()<n
    q={k:src[k][:n] for k in ("dates","g","g7","ud1","uneg","recovery","cooldown_rule","risk")}
    q.update(events=np.isin(np.arange(n),ix),calendar=q["dates"],bm=src["bm"],tickers=ticks,risk_mode=np.zeros(n,"u1"))
    spy=[np.where(src[flag][:n,j],src[k][:n,j],np.nan) for k,flag in [("O","observed"),("L","low_observed")]]
    spy.append(src["close"][-len(src["dates"]):,j][:n])
    op,lo,cl=(pd.DataFrame(np.column_stack((data[k],col))) for k,col in zip(("O","L","C"),spy))
    q["close"]=cl.to_numpy()
    carried=cl.ffill()
    prev=carried.shift()
    def pad(frame,fill):
        return np.column_stack((frame.to_numpy(),np.full((n,2),fill)))
    q["O"]=pad(op.fillna(prev).fillna(1.),1.)
    q["L"]=pad(lo.fillna(prev).fillna(1.),1.)
    q["C"]=pad(carried.fillna(1.),1.)
    q["PC"]=pad(prev.fillna(1.),1.)
    q["observed"]=pad(op.notna(),True)
    q["low_observed"]=pad(lo.notna(),True)
    q["gap"]=pad((op/prev-1).fillna(0.),0.)
    q["UH"]=q["SA"]=np.zeros_like(q["O"],dtype=bool)
    trail(q)
    brake(q,params()[0])
    q={k:np.ascontiguousarray(x) if x.ndim else x for k,x in q.items()}
    for k in ("O","PC","C","L","width","gap","dist"):
        assert q[k].dtype==np.float64 and q[k].shape==(n,cash+2)
    assert np.isfinite(q["dist"]).all() and np.isfinite(q["gap"]).all()
    z=SimpleNamespace(q=q,days=days,n=n,cash=cash,start=days.get_loc(model.BEGIN),first=ix[0],
                      test=np.ones(len(ix),bool),ix=ix,cut=cut,empty=np.zeros(len(ix),"u1"),
                      unit=np.ones(len(ix)),prev=[q[k].ctypes.data for k in ("C","low_observed","width","recover")])
    pairs={}
    for key,k in [("D","D"),("NO_CLUSTER","N")]:
        p=rk[k].astype(float)
        assert np.isfinite(p[:,:,:5]).all()
        assert ((p[:,:,:2]>=0)&(p[:,:,:2]<=len(names))).all()
        p[:,:,:2]=np.where(p[:,:,:2]==len(names),cash,p[:,:,:2])
        pairs[key]=(p,rk[k.lower()].astype("u1"))
    return z,pairs

def din(z,feat):
    src=np.load("tmp185/coppie_train.npz")
    x=src["x"]
    assert src["r"].tolist()==ref.train
    B,H=feat.shape[:2]
    block=np.full((B,H,24),np.nan)
    block[:,:,:6]=feat
    days=z.days[z.ix[z.test]]
    block[:,:,9]=days.to_period("M").asi8
    block[:,:,11]=0
    block[:,:,12]=.5
    block[:,:,13]=0
    block[:,:,16]=[d.toordinal() for d in days]
    block[:,:,17]=[d.toordinal() for d in z.days[z.cut[z.test]]]
    y=block.reshape(-1,24)
    n=x.shape[1]
    y=np.resize(y,(((len(y)+n-1)//n)*n,24))
    dat=np.concatenate([x,y.reshape(-1,n,24)])
    p,logs=met.forecast(dat,len(x))
    w=met.policies(dat[len(x):],p[len(x):])[:,met.DINAM.index("DIN")].reshape(-1)[:B*H].reshape(B,H)
    logs=logs.loc[logs.area.eq("USA") & (logs.trimestre>="2024-01")].copy()
    assert (logs.ultimoEsito<=logs.cutoff).all() and (logs.ultimoEsito<logs.trimestre+"-01").all()
    return w,logs

def weekly(z,a,b):
    ev=pd.read_csv("et186/out/calendario_USA.csv")
    old=np.load("tmp186/input_USA.npz")
    usa=np.load("tmp/prices_USA.npz")
    ks=ev.k.to_numpy()
    dt=pd.DatetimeIndex(ev.lettura)
    orig=pd.DatetimeIndex(usa["dates"])
    np.testing.assert_array_equal(dt.to_numpy(),orig[ks].to_numpy())
    np.testing.assert_array_equal(ks,old["ks"])
    np.testing.assert_array_equal(z.days.to_numpy(),orig[:z.n].to_numpy())
    mo=dt.to_period("M")
    pi=np.searchsorted(z.ix,ks,side="right")-1
    grant=(mo==pd.DatetimeIndex(ev.pianoAttivo).to_period("M"))&(mo==(dt+pd.Timedelta(days=7)).to_period("M"))&ev.primario.to_numpy()&ev.extra.to_numpy()
    grant &= (pi>=0)&(ks<z.n)&(mo.asi8>=met.START)
    k=ks[grant]
    a=a[:,pi[grant]]
    b=b[:,pi[grant]]
    q=z.q
    raw=q["close"][-z.n:]
    frame=pd.DataFrame(np.log(np.where((raw>0)&q["low_observed"][:,:z.cash],raw,np.nan)))
    result=[]
    for col in [frame.diff(5),frame.diff(21),frame.diff(63),frame.diff().rolling(21,min_periods=18).std(),frame-frame.rolling(21,min_periods=18).max()]:
        result.append(col.to_numpy()[k-1])
    full=np.pad(np.stack(result,-1),((0,0),(0,2),(0,0)),constant_values=np.nan)
    bm=full[:,list(q["tickers"]).index(q["bm"].item())]
    u=full[np.arange(len(k))[None,:,None],a]
    avg=(u[:,:,0]+u[:,:,1])/2
    U=np.concatenate([u,u-avg[:,:,None,:],np.broadcast_to(bm[None,:,None,:],u.shape)],-1)
    xu=old["U"][:,:,:2]
    yu=old["Y"][:,:,1:3]
    prices=usa["O"]
    ids=old["id"][:,:,:2]
    ret=prices[(ks+5)[None,:,None],ids]/prices[ks[None,:,None],ids]-1
    np.testing.assert_array_equal(ret,old["returns"][:,:,:2])
    np.testing.assert_array_equal(yu,(ret>0)&(ret-ret[:,:,::-1]>.03))
    pred=np.full(a.shape,np.nan)
    thr=np.full(len(k),np.nan)
    logs=[]
    for month in mo[grant].unique():
        first=np.flatnonzero(orig.to_period("M")==month)[0]
        take=ks+5<first
        te=mo[grant]==month
        assert ks[take].max()+5<first<=k[te].min()
        lab=np.broadcast_to(ks[take][None,:,None],(len(ref.train),take.sum(),2))
        yh,_,cut,_,_=ref.reg(xu[ref.train][:,take],yu[ref.train][:,take],lab,U[:,te],True)
        pred[:,te]=yh
        thr[te]=cut
        logs.append((str(month),str(orig[ks[take].max()+5].date()),cut))
    flags=np.where((pred.max(-1)>thr)&(pred[:,:,0]!=pred[:,:,1]),np.where(pred[:,:,0]>pred[:,:,1],a[:,:,0]+1,a[:,:,1]+1),0)
    same=(np.sort(a,axis=-1)==np.sort(b,axis=-1)).all(-1)
    out=np.zeros((len(a),len(NOMI),z.n),np.int32)
    out[:,1,k]=np.where(same,flags,0)
    out[:,2,k]=flags
    return out,pd.DataFrame(logs,columns=["mese","ultimo_O7","soglia_O7"])

def signals(z,pairs):
    old_market,old_choices=md.market,md.choices
    md.market=lambda m:z
    md.choices=lambda m,k:pairs[k]
    try:
        B=len(pairs["D"][0])
        D=[md.path("USA",j,"D") for j in range(B)]
        N=[md.path("USA",j,"NO_CLUSTER") for j in range(B)]
    finally:
        md.market,md.choices=old_market,old_choices
    feat=np.stack([md.features(t) for t in N])
    dinw,dl=din(z,feat)
    alerts,wl=weekly(z,np.stack([t.ids for t in N]),np.stack([t.ids for t in D]))
    ids=np.full((B,len(NOMI),z.n,2),z.cash,np.int64)
    w=np.zeros(ids.shape)
    mode=np.zeros(ids.shape[:-1],np.uint8)
    for j,(t,r) in enumerate(zip(D,N)):
        r.info[z.test,1]=dinw[j]
        for k,p,key in [(0,t,"U0000"),(2,r,"E0000"),(3,t,"E0414")]:
            ids[j,k],w[j,k]=md.run(p,key,reserve=True,output=True)
            mode[j,k]=p.mode
    for v in (ids,w,mode):
        v[:,1]=v[:,0]
    assert (w[ids<0]==0).all() and (ids<=z.cash).all()
    ids[ids<0]=z.cash
    assert np.isfinite(w).all() and (w>=0).all() and (w.sum(-1)<=1+1e-14).all()
    return dict(ids=ids,w=w,mode=mode,alert=alerts,din=dinw),dl,wl

def check():
    z=md.market("USA")
    q=dict(np.load("tmp/prices_USA.npz"))
    z.q=q
    before={k:q[k] for k in ("width","recover","dist")}
    trail(q)
    brake(q,params()[0])
    for key in before:
        np.testing.assert_array_equal(q[key],before[key],err_msg=key)
    z.q=q={k:np.ascontiguousarray(x) if x.ndim else x for k,x in q.items()}
    z.prev=[q[k].ctypes.data for k in ("C","low_observed","width","recover")]
    sel=[0,1,2,90]
    pairs={k:(p[sel],m[sel]) for k,(p,m) in ref.loadpair("USA",0).items()}
    test,d,w=signals(z,pairs)
    p=np.load("tmp201/piani_USA.npz")
    np.testing.assert_array_equal(test["din"],np.load("tmp201/pesi_USA.npz")["w"][sel])
    for key in ("ids","w","mode"):
        np.testing.assert_array_equal(test[key][:,:3],p[key][sel][:,[0,0,4]],err_msg=key)
    np.testing.assert_array_equal(test["alert"][:,1:3],p["alert"][sel])
    print("Parità ET201 su USA. Verifiche iniziali",d.iloc[0].to_dict(),w.iloc[0].to_dict(),flush=True)

def prefix(data,rk,out,z,last="2025-07-02"):
    # I piani a monte sono verificati da ranking.py. Qui si controlla la trasformazione da coppie a pesi.
    n=z.days.get_loc(last)+1
    h=(z.ix<n).sum()
    assert z.ix[h-1]==n-1
    a=dict(tickers=data["tickers"],dates=data["dates"][:n])
    for key in ("O","L","C"):
        a[key]=data[key][:n].copy()
        a[key][-1]*=np.random.default_rng(203).uniform(.55,1.55,size=a[key].shape[1])
    r=dict(tickers=rk["tickers"],ix=z.ix[:h],cut=z.cut[:h])
    for k in ("D","N"):
        r[k]=rk[k][:,:h]
        r[k.lower()]=rk[k.lower()][:,:n]
    short,pairs=stock_market(a,r)
    test,_,_=signals(short,pairs)
    for k in ("ids","w","mode","alert"):
        np.testing.assert_array_equal(test[k],out[k][:,:,:n],err_msg=k)
    np.testing.assert_array_equal(test["din"],out["din"][:,:h])
    for k in ("dist","width","recover"):
        np.testing.assert_array_equal(short.q[k],z.q[k][:n],err_msg=k)
    print("Corrispondenza fino al",last,"incluse perturbazioni dell'ultima barra",flush=True)

def main():
    data=np.load(T/"prezzi.npz")
    rk=np.load(T/"rank.npz")
    z,pairs=stock_market(data,rk)
    out,dl,wl=signals(z,pairs)
    assert (out["ids"]!=z.cash-1).all()
    assert (out["alert"]<z.cash).all()
    z.q["risk_mode"][:]=0
    start=int(rk["start"])
    mesi=np.flatnonzero(~z.days.to_period("M").duplicated())
    assert start<z.ix[0] and not out["w"][:,:,:z.ix[0]].any()
    assert not out["alert"][:,:,:z.ix[0]].any()
    if "--prefix" in sys.argv:
        prefix(data,rk,out,z)
    np.savez_compressed(T/"q.npz",**z.q)
    np.savez_compressed(T/"pesi.npz",**out,ix=z.ix,cut=z.cut,start=start,mesi=mesi[mesi>=start],nomi=NOMI,dates=z.q["dates"])
    log=pd.DataFrame({"piano":z.days[z.ix],"chiusura":z.days[z.cut]})
    log["mese"]=log.piano.dt.strftime("%Y-%m")
    log["trimestre"]=log.piano.dt.to_period("Q").dt.start_time.dt.strftime("%Y-%m")
    pre=params()[1][["month","last_target","last_admission"]].copy()
    pre["mese"]=pre.month.dt.strftime("%Y-%m")
    log=log.merge(pre.drop(columns="month"),on="mese",how="left").merge(wl,on="mese",how="left").merge(dl,on="trimestre",how="left")
    assert len(log)==len(z.ix) and log.ultimoEsito.notna().all()
    log.to_csv(T/"pesi_tempi.csv",index=False,float_format="%.12g")
    print("Pesi e dati pronti",out["w"].shape,"O_7",np.count_nonzero(out["alert"],axis=(0,2)),flush=True)

if __name__=="__main__":
    if "--check" in sys.argv:
        check()
    else:
        main()
