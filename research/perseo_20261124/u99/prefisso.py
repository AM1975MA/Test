"""Write physically shorter input files for the independent prefix check."""
import argparse
from pathlib import Path
import numpy as np


def truncate(cache, out):
    out.mkdir(exist_ok=True, parents=True)
    for m in ["EU", "USA", "TR"]:
        with np.load(cache/(m+".npz")) as f:
            dates = f["dates"]
            kept = np.asarray(dates, dtype="datetime64[D]") <= np.datetime64("2025-06-30")
            stop = int(kept.sum())
            assert kept[:stop].all() and not kept[stop:].any()
            columns = {"names": f["names"], "dates": dates[:stop]}
            for k in ("close", "volume"):
                source = f[k]
                # Preserve the source array order: it determines floating-point reduction order.
                order = "F" if source.flags.f_contiguous else "C"
                columns[k] = np.array(source[:stop], order=order, copy=True)
        np.savez_compressed(out/(m+".npz"), **columns)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("cache", type=Path)
    p.add_argument("out", type=Path)
    a = p.parse_args()
    truncate(a.cache, a.out)
