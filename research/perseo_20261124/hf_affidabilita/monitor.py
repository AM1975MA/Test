"""Generate an offline reader from previously published, anonymised estimates."""
from pathlib import Path
import csv, gzip, lzma, json, hashlib
from collections import defaultdict

def read(name,opener=open):
    with opener(Path("results")/name,"rt",encoding="utf-8") as f:
        return list(csv.DictReader(f))

def build():
    key=lambda r:(r["market"],r["date"])
    bands=defaultdict(list)
    for r in read("B_previsioni.csv.xz",lzma.open):
        if r["group"]=="pair":
            assert r["latest"]<r["date"]
            bands[key(r)].append([int(r["row"]),float(r["T2"]),float(r["multi"]),float(r["mix"])])
    actual={key(r):r for r in read("esiti.csv.gz",gzip.open) if r["support"]=="base"}
    data=defaultdict(dict)
    for r in read("stime_mensili.csv"):
        market,d=key(r)
        if d<"2022-07":continue
        lines=bands[key(r)]
        assert len(lines)==2
        fields=["pred_mae_price","pred_mae_toto","mae_threshold","pred_orig_fail_local",
                "pred_orig_fail_price","pred_orig_fail_toto","pred_weight_fail_price","pred_weight_fail_toto"]
        f=[float(r[c]) for c in fields]
        assert (f[1]>f[2])==(r["mae_toto"]=="True") and (f[0]>f[2])==(r["mae_price"]=="True")
        assert (f[7]>.5)==(r["pari_toto"]=="True") and (f[6]>.5)==(r["pari_price"]=="True")
        y=actual.get(key(r))
        data[d[:7]][market]=dict(d=d,lines=lines,f=f,
            result=([y["end"]]+[float(y[k]) for k in ("mae","orig_ic","portfolio")]) if y else None)
    assert len(data)==52 and all(len(o)==3 for o in data.values())
    assert sum(all(r['result'] for r in o.values()) for o in data.values())==45
    body=Path("monitor.template").read_text().replace("__ARCHIVE__",json.dumps(data,allow_nan=False,separators=(',',':'),sort_keys=True))
    Path("Perseo_HF03.html").write_text(body)
    print(hashlib.sha256(body.encode()).hexdigest())

if __name__=="__main__":build()
