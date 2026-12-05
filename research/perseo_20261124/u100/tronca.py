from pathlib import Path
import argparse
import numpy as np


def truncate(cache,out):
    out.mkdir(exist_ok=True,parents=True)
    for m in ["EU","USA","TR"]:
        with np.load(cache/(m+".npz")) as f:
            dates=np.asarray(f["dates"],dtype="datetime64[D]")
            stop=dates.searchsorted(np.datetime64("2025-06-30"),side="right")
            cols={"names":f["names"],"dates":f["dates"][:stop]}
            for k in ("open","close","volume","high","low"):
                a=f[k]
                cols[k]=np.array(a[:stop],order="F" if a.flags.f_contiguous else "C",copy=True)
        np.savez_compressed(out/(m+".npz"),**cols)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("cache",type=Path)
    p.add_argument("out",type=Path)
    a=p.parse_args()
    truncate(a.cache,a.out)
