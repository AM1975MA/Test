"""Rigenera i pannelli parentali e verifica gli input di riferimento e la storia troncata."""
import argparse
import hashlib
from pathlib import Path
import tempfile
import pandas as pd
from common import OUT,PREV,KEY,MARKETS,load_csv,save
from dati import form
from code_decile import prepare

def check(name):
    rows=[]
    with tempfile.TemporaryDirectory() as tmp:
        folder=Path(tmp)
        for span in ("full","prefix"): form(name,span,folder)
        prepare(name,folder)
        for stem in ("pannello","distribuzione"):
            for span in ("full","prefix"):
                path=Path(f"{stem}_{name}_{span}.csv.gz")
                expected=load_csv(PREV/path)
                actual=load_csv(folder/path)
                pd.testing.assert_frame_equal(actual,expected,rtol=1e-10,atol=1e-12)
                rows.append(dict(market=name,table=stem,span=span,n=len(actual),
                                 archive_sha256=hashlib.sha256((PREV/path).read_bytes()).hexdigest()))
    save(pd.DataFrame(rows),OUT/f"verifica_fonti_{name}.csv")
if __name__=="__main__":
    a=argparse.ArgumentParser();a.add_argument("market",choices=MARKETS);check(a.parse_args().market)
