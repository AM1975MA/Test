"""Rapporto HTML offline. Non usa risorse esterne."""
from comune import *
import json

a=read(OUT/"avvisi.csv.gz")
s=read(OUT/"metriche.csv")
m=read(OUT/"mensile.csv")
b=read(OUT/"bande.csv")
s=s[(s.scope=="ORIG")&(s["sample"]=="Comuni")&(s.seed==SEED)]
b=b[(b.calendar=="ordinato")&(b.block==6)&(b.contrast=="C_B")]
info={}
for (market,h),v in s.groupby(["market","h"]):
    t=v.set_index("model")
    ci=b[(b.market==market)&(b.h==h)].iloc[0]
    case=m[(m.h==h)&(m.market==market)]
    rows=[]
    for rec in case.sort_values("date").itertuples():
        frame=a[(a.date==rec.date)&(a.market==market)&(a.h==h)].sort_values("position")
        assert len(frame)==10
        details=[[int(e.position),e.ticker,int(e.err),round(100*e.prob,1),
                  round(100*e.Grezzo,1),round(100*e.B,1),round(100*e.C,1),
                  bool(e.flag_Grezzo),bool(e.flag_B),bool(e.flag_C)] for e in frame.itertuples()]
        rows.append([rec.date,round(rec.C_B*1000,4),int(rec.err),details])
    info[market+h]=dict(gain=ci.delta*1000,low=ci.l95*1000,high=ci.u95*1000,
          trimmed=ci.without_best*1000,errors=int(t.loc["C","errors"]),
          stats=[[int(t.loc[k,"hits"]),t.loc[k,"brier"]] for k in ["Grezzo","B","C"]],rows=rows)
assert len(info)==6 and all(len(v["rows"])==31 for v in info.values())
page=Path("codice/modello.html").read_text().replace("%%DATA%%",json.dumps(info,ensure_ascii=False,separators=(',',':'),allow_nan=False).replace("</","<\\/"))
Path("Perseo_ET22_Affidabilita.html").write_text(page)
