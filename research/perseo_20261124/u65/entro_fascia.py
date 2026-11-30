"""Obiettivo locale esplorativo: distinguere famiglie con volatilità passata simile."""
import numpy as np
import pandas as pd
from scipy.stats import rankdata
from sklearn.linear_model import Ridge

from addestra_tr import ASOF, FEATURES, JULY, REFERENCE, RESULTS, coefficients, differences, metrics


def train_moments(xs,returns,bands):
    grams,gradients=[],[]
    for x,y,b in zip(xs,returns,bands,strict=True):
        observed=np.isfinite(y) & (b>=0)
        gram=np.zeros((len(FEATURES),len(FEATURES)))
        gradient=np.zeros(len(FEATURES))
        for band in range(5):
            good=observed & (b==band)
            vals=x[good]
            assert len(vals)>1
            centered=vals-vals.mean(axis=0)
            target=(rankdata(y[good])-.5)/len(vals)-.5
            gram+=centered.T@centered
            gradient+=centered.T@target
        grams.append(gram/observed.sum())
        gradients.append(gradient/observed.sum())
    return np.stack(grams),np.stack(gradients)


def independent(x,y,bands,mature):
    design,targets,weights=[],[],[]
    for t in mature:
        good=np.isfinite(y[t]) & (bands[t]>=0)
        for group in range(5):
            sel=good & (bands[t]==group)
            sample=pd.DataFrame(x[t,sel])
            vals=pd.Series(y[t,sel])
            design.append((sample-sample.mean()).to_numpy())
            targets.append(((vals.rank()-.5)/len(vals)-.5).to_numpy())
            weights.append(np.full(len(vals),1/(good.sum()*len(mature))))
    return Ridge(alpha=.02,fit_intercept=False).fit(np.vstack(design),np.concatenate(targets),
                     sample_weight=np.concatenate(weights)).coef_


def run():
    with np.load(REFERENCE/"PANNELLO_MENSILE.npz") as p:
        x=p["x"][:,:,:5].astype(float)
        y=p["y"]
        names,isin,rep=p["families"],p["isin"],p["representative"]
        dates,ends,known=[pd.DatetimeIndex(p[k]) for k in ("dates","end","known")]
    present=rep>=0
    bands=np.full(present.shape,-1,int)
    bands[present]=np.minimum(4,np.floor(5*(x[:,:,3][present]+.5)).astype(int))
    gram,grad=train_moments(x,y[:,:,0],bands)
    fits,rows=[],[]
    freeze=known[dates.get_loc(JULY)]
    bounds={pd.Timestamp("2021-10-01"),JULY,dates[-1],ASOF}
    for t in range(len(dates)+1):
        final=t==len(dates)
        date=ASOF if final else dates[t]
        cutoff=ASOF if final else min(known[t],freeze)
        used=np.flatnonzero(ends<cutoff)
        if len(used)<24:
            continue
        w=coefficients(gram,grad,used)
        if date in bounds:
            np.testing.assert_allclose(w,independent(x,y[:,:,0],bands,used),atol=1e-10)
        fits.append(dict(data=date,ultimo=final,limite=cutoff,ultimo_esito=ends[used[-1]],mesi=len(used),
                         **dict(zip(FEATURES,w,strict=True))))
        if final:
            continue
        scores=np.full(len(names),np.nan)
        for group in range(5):
            sel=(bands[t]==group)
            vals=x[t,sel]
            scores[sel]=(vals-vals.mean(axis=0))@w
        candidates=np.flatnonzero(np.isfinite(scores))
        np.testing.assert_array_equal(candidates,np.flatnonzero(present[t]))
        order=candidates[np.lexsort((names[candidates],-scores[candidates]))]
        a,b=order[:2]
        assert a!=b and rep[t,a]!=rep[t,b]
        for lag in (0,1):
            rows.append(dict(data=date.strftime("%Y-%m-%d"),fine=ends[t],periodo="STORIA" if date<JULY else "LUG_OTT",
                    modello="ENTRO_FASCIA",ritardo=lag,candidati=len(order),A=isin[rep[t,a]],B=isin[rep[t,b]],
                    famiglia_A=names[a],famiglia_B=names[b],vol_pct_A=x[t,a,3]+.5,vol_pct_B=x[t,b,3]+.5,
                    **metrics(scores,order,y[t,:,lag])))
    df=pd.DataFrame(rows)
    base=pd.read_csv(RESULTS/"MESI.csv")
    comparison=differences(pd.concat([base[base.modello.eq("FAMIGLIE")],df],ignore_index=True),
                           contrasts=[("ENTRO_FASCIA","FAMIGLIE")])
    primary=df[df.ritardo.eq(0)].merge(base[base.modello.eq("FAMIGLIE") & base.ritardo.eq(0)],
               on="data",suffixes=("_fasce","_base"),validate="one_to_one")
    primary["delta_percentile"]=primary.percentile2_fasce-primary.percentile2_base
    primary["periodo"]=np.where(primary.periodo_fasce.eq("STORIA"),primary.data.str[:4],"LUG_OTT")
    by_year=(primary.groupby("periodo",as_index=False).agg(cicli=("data","count"),appaiati=("delta_percentile","count"),
                                                         delta_percentile=("delta_percentile","mean")))
    for key,table in (("FIT_FASCE",pd.DataFrame(fits)),("MESI_FASCE",df),
                      ("CONFRONTO_FASCE",comparison),("CONFRONTO_FASCE_ANNI",by_year)):
        table.to_csv(RESULTS/(key+".csv"),index=False,float_format="%.12g")


if __name__=="__main__":
    run()
