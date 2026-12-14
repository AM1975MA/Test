"""Produce le sole grandezze derivate necessarie alla replica pubblica."""
import os, sys, tempfile, subprocess, hashlib
from comune import *

def check(path):
    for line in Path("INPUT.sha256").read_text().splitlines():
        sha, name = line.split(None, 1)
        if hashlib.sha256((path/name).read_bytes()).hexdigest()!=sha:
            raise ValueError(f"Impronta inattesa per {name}")

def verify(path, f, u, z, p, a):
    """Ricalcolo da 105 sole chiusure anteriori e ristima indipendente della base ET21."""
    orig = Path.cwd()
    src = (orig/"../et21/codice").resolve()
    sys.path.insert(0,str(src))
    evidence=[]
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(["g++","-std=c++17","-O3","-fopenmp","-shared","-fPIC",
                        str(src/"cubo.cpp"),"-o",tmp+"/cubo.so"],check=True)
        try:
            os.chdir(tmp)
            from movimento import past_features
            from modelli import pred
            for m, g in f.groupby("market"):
                with np.load(path/"dati"/(m+".npz")) as q:
                    days=pd.DatetimeIndex(q["dates"])
                    t=days.get_indexer(pd.to_datetime(g.date))
                    j=pd.Index(q["names"]).get_indexer(g.ticker)
                    assert t.min()>=105 and j.min()>=0 and (days[t-1]==pd.to_datetime(g.prior)).all()
                    x=q["close"][t[:,None]+np.arange(-105,0),j[:,None]]
                w=np.diff(np.log(np.where(x>0,x,np.nan)),axis=1)
                h,v,_,_=past_features(w)
                new=motion(v,h.stability)
                cols=["r1","r3","renergia","stability","persistence","quality","D","trend"]
                for k,v1,v2 in [("ET21",h[cols],g[cols]),("fasori",v,u[g.index]),
                                 ("moto",new,z.iloc[g.index])]:
                    np.testing.assert_allclose(v1,v2,rtol=1e-10,atol=1e-11,equal_nan=True)
                    evidence.append((k,m,len(g),np.nanmax(abs(np.asarray(v1)-np.asarray(v2)))))
            with np.load(path/"risultati/segnali.npz") as q:
                X=q["Q"]
            for hh in H:
                b=a[a.h==hh].reset_index(drop=True)
                assert b[KEY].equals(f[KEY])
                test=b[b.date>="2022-01-01"]
                pp=p[p.h==hh].reset_index(drop=True)
                assert test[KEY].reset_index(drop=True).equals(pp[KEY])
                assert test.valid.reset_index(drop=True).equals(pp.valid)
                assert test.end.reset_index(drop=True).equals(pp.end)
                np.testing.assert_equal(test.ret.values,pp.ret.values)
                pp.index=test.index
                diffs=[]
                for cut, g in pp.groupby("cut"):
                    tr=b[b.valid & (b.end<cut)]
                    assert tr.end.max()==g.latest.iloc[0]<cut<=g.date.min()
                    wt=1/(3*tr.groupby("market").date.transform("nunique")*
                          tr.groupby(PLAN).market.transform("size"))
                    for seed in [SEED,11,37]:
                        suffix="" if seed==SEED else "_"+str(seed)
                        prob,r=pred(X[tr.index],X[g.index],tr.ret.values,wt.to_numpy(),seed)
                        diffs.extend(abs(g["Q"+suffix]-prob))
                        diffs.extend(abs(g["r_Q"+suffix]-r))
                assert max(diffs)<1e-12
                evidence.append(("Q2",hh,len(diffs),max(diffs)))
        finally:
            os.chdir(orig)
    save(pd.DataFrame(evidence,columns=["test","group","n","maxabs"]),OUT/"parita.csv")

def main(path):
    check(path)
    d=path/"risultati"
    f=read(d/"variabili.csv.gz")
    with np.load(d/"fasori.npz") as q:
        u=q["u"]
    assert len(f)==len(u)==2651 and (f.prior<f.date).all()
    z=motion(u, f.stability)
    a=read(d/"esiti.csv.gz")
    p=read(d/"previsioni_alberi.csv.gz")
    p=p[p.h.isin(H)].copy()
    assert len(p)==3760 and (p.latest<p.cut).all() and (p.cut<=p.date).all()
    verify(path,f,u,z,p,a)
    vars0=f[KEY+["prior","renergia","stability","persistence","quality"]].copy()
    vars0["abs_r1"]=abs(f.r1)
    vars0["abs_r3"]=abs(f.r3)
    vars0["d_sign"]=np.sign(f.D*f.trend).where(abs(f.D)>1e-12)
    extra=pd.concat([vars0,z],axis=1)
    keys=KEY+["h","position","slot","archive_fallback","cut","latest"]
    scores=["Q","r_Q","Q_11","r_Q_11","Q_37","r_Q_37"]
    ex=p[keys+scores].merge(extra,on=KEY,how="left",validate="m:1")
    assert len(ex)==len(p) and (ex.prior<ex.date).all()
    save(ex,DATA/"segnali.csv.gz")
    y=p[KEY+["h","end","valid"]].copy()
    y["positivo"]=(p.ret>0).astype(float).where(p.ret.notna())
    for suff in ("","_11","_37"):
        y["ae"+suff]=abs(p.ret-p["r_Q"+suff])
    save(y,DATA/"esiti.csv.gz")
    save(read(path/"dati/mesi.csv"),DATA/"mesi.csv")
    print("Parità ET21, variabili e previsioni",len(ex))

if __name__=="__main__":
    main(Path(sys.argv[1]).resolve())
