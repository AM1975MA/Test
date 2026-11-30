"""Verifica indipendente delle scelte, dei quattro cicli TR e dell'uso degli input nei fit TR."""
import argparse
import hashlib
import io
import json
from pathlib import Path
from zipfile import ZipFile

import joblib
import numpy as np
import pandas as pd

HERE=Path(__file__).resolve().parent
P=HERE/"results"


def inspect_fits(inputs):
    with ZipFile(next(inputs.rglob("PERSEO_U19_CODICE_RISULTATI.zip"))) as z:
        prefix="results/fits/TR_2026/"
        fit=json.loads(z.read(prefix+"DONE.json"))
        sha=json.loads(z.read(prefix+"FINALIZED.json"))["models"]
    assert fit["cutoff"]=="2026-01-01"
    schema=fit["prediction_feature_schema"]
    listed={k:[n for n in schema[k] if "acc_" in n] for k in ("RETURN","HYBRID")}
    chosen=np.flatnonzero([n in listed["HYBRID"] for n in schema["HYBRID"]])
    rows=[]
    with ZipFile(next(inputs.rglob("PERSEO_U19_MODELLI_TR.zip"))) as z:
        for head in ("C21","C42","C63","ORIGINAL_P15"):
            for seed in (101,211,307):
                filename=f"{head}_ET_{seed}.joblib"
                buf=z.read(prefix+filename)
                assert hashlib.sha256(buf).hexdigest()==sha[filename]
                trees=joblib.load(io.BytesIO(buf))
                assert trees.n_features_in_==len(schema["HYBRID"])
                split=np.concatenate([t.tree_.feature for t in trees.estimators_])
                splits=split[split>=0]
                for i in chosen:
                    rows.append(dict(head=head,seed=seed,feature=schema["HYBRID"][i],nodes=(splits==i).sum(),
                                     total_nodes=len(splits),impurity_share=trees.feature_importances_[i]))
    return listed,pd.DataFrame(rows)


def main(inputs):
    data=pd.read_csv(P/"CICLI.csv");r=pd.read_csv(P/"RANKING.csv");t=pd.read_csv(P/"TR_TITOLI.csv")
    assert len(data)==984 and len(r)==492
    for v in ("acc","mom"):
        flag=(data[v+"_native"]>data[v+"_plan"]+1e-12)&data["diff"]
        np.testing.assert_array_equal(flag,data[v+"_switch"])
        expected=np.where(flag,data.native_switch_gross,data.target_gross)
        np.testing.assert_allclose(data[v+"_gross"],expected,atol=1e-9,equal_nan=True)
        for column in ("_switch","_plan","_native"):
            p=data.pivot(index=["market","date","check"],columns="lag",values=v+column)
            np.testing.assert_allclose(p[0],p[1],atol=1e-12,equal_nan=True)
    ref=pd.read_csv(HERE.parent/"u61/results/MESI.csv")
    combined=r.merge(ref[["market","date","lag","NATIVO_PAIR"]],on=["market","date","lag"],validate="one_to_one")
    np.testing.assert_allclose(combined.native_pair,combined.NATIVO_PAIR,atol=1e-9,equal_nan=True)
    tr=data.query("market=='TR' and lag==0 and period=='ESTENSIONE' and check==0").copy()
    for row in tr.itertuples():
        g=t[(t.date==row.date)&(t.check==0)]
        for field,selector in (("native","in_native"),("plan","in_plan")):
            sub=g[g[selector]]
            np.testing.assert_allclose((sub.recent-sub.old).mean(),getattr(row,"acc_"+field),atol=1e-9)
            np.testing.assert_allclose(sub.outcome.mean(),row.target_gross if field=="plan" else row.native_switch_gross,atol=1e-9)
    features,models=inspect_fits(inputs)
    models.to_csv(P/"USO_FEATURE_TR.csv",index=False,float_format="%.8g")
    checks=dict(piani=len(data),ranking=len(r),cicli_TR=len(tr),modelli_ET_con_accelerazione=int(models.groupby(["head","seed"]).nodes.sum().gt(0).sum()),
                schema_2026=features,verified_ensemble="TR_2026")
    (P/"QA.json").write_text(json.dumps(checks,indent=2)+"\n")
    print(checks)


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--inputs",type=Path,required=True)
    main(parser.parse_args().inputs)
