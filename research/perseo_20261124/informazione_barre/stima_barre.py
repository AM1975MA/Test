"""Confronti incrementali sui medesimi dati e sui medesimi mesi maturi."""
import numpy as np
import pandas as pd
from scipy.special import logit,expit
from estrai import OUT,KEY,BASE,MODELS,load_csv,save,CUT
from modelli_momenti import fit_offset, weights


def run(span):
    data=load_csv(OUT/f"variabili_{span}.csv.gz")
    data["month"]=data.date.dt.to_period("M")
    intercepts=["int_"+m for m in ("USA","EU","TR")]
    for col in intercepts: data[col]=data.market.eq(col[4:]).astype(float)
    cols=intercepts+BASE+MODELS["INSIEME"]
    x=data[cols].to_numpy()
    offset=logit(np.clip(data.dir_upper.to_numpy(),1e-6,1-1e-6))
    result=[];fits=[]
    for month,g in data.groupby("month"):
        tr=data[data.end.lt(month.start_time)&data.upper.notna()]
        if tr.month.nunique()<12: continue
        ii=tr.index.to_numpy();jj=g.index.to_numpy()
        w=weights(tr,np.ones(len(tr)))
        assert np.isclose(w.sum(),tr.month.nunique())
        rows=g[KEY+["known","end","upper","forward_return","dir_upper"]].copy()
        for rule,added in MODELS.items():
            subset=intercepts+BASE+added
            kk=[cols.index(k) for k in subset]
            b=fit_offset(x[np.ix_(ii,kk)],tr.upper.to_numpy(),w,offset[ii])
            rows[rule]=expit(offset[jj]+x[np.ix_(jj,kk)]@b)
            fits.append(dict(month=str(month),method=rule,n=len(tr),last_label=tr.end.max(),**dict(zip(subset,b))))
        result.append(rows)
    out=pd.concat(result,ignore_index=True).sort_values(KEY).reset_index(drop=True)
    save(out,OUT/f"previsioni_{span}.csv.gz")
    save(pd.DataFrame(fits),OUT/f"coefficienti_{span}.csv")
    return out


if __name__=="__main__":
    f=run("full")
    p=run("prefix")
    cols=KEY+["known","dir_upper",*MODELS]
    pd.testing.assert_frame_equal(f[f.date<=CUT][cols].reset_index(drop=True),p[cols],atol=1e-12,rtol=1e-12)
    print("Previsioni sul prefisso verificate",len(p))
