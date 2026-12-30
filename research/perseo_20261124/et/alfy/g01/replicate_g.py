"""Replicate historical control separately, without fitting low-threshold corrupted outcomes."""
import os,sys,shutil,json
from pathlib import Path
import run_g
import pandas as pd,numpy as np
from panel_g import load,add_features,audit,green
from noise_g import LEVELS
def control():
    green()
    assert 'passed' in Path('results/preflight.txt').read_text()
    assert audit(False)>0
    run_g.P=Path('private/reference')
    run_g.P.mkdir(exist_ok=True)
    run_g.Q=add_features(load(True))
    run_g.build(('USA',1000000))
    run_g.evaluate(('USA',1000000))
    # Other levels only for the audit, with no modelling of the invalidated data.
    for lev in LEVELS:
        if lev==1000000:continue
        dest=run_g.P/str(lev)
        dest.mkdir(exist_ok=True)
        run_g.generator.P=dest
        run_g.generator.make(run_g.pair(run_g.Q,lev),'USA')
    import inspect_g
    inspect_g.P=run_g.P
    inspect_g.inspect('USA')
    shutil.copyfile(run_g.P/'USA_gaps.csv','private/USA_initial.csv')
    a=pd.read_csv('private/USA_initial.csv')
    assert set(a.loc[a.gap.abs()>.5,'asset'])==set(['BTF','FRAK','FFR','WBND'])
if __name__=='__main__':control()
