import os
for k in ['OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS']:os.environ[k]='1'
import sys,json
from pathlib import Path
src=Path('olc16_contextual_rank_20261102');sys.path.insert(0,str(src/'src'))
from experiment import load_groups,fit_year,eligible,folds
import numpy as np,pandas as pd
out=Path('results');out.mkdir(exist_ok=True)
g,f,c=load_groups();audit=[];models={}
for year in range(2021,2027):
    cut=pd.Timestamp(year,1,1)
    prior=eligible(g,cut)
    assert all(t['date']<t['available']<cut for t in prior)
    cv=folds(g,cut)
    for y,tr,val in cv:
        assert max(t['available'] for t in tr)<pd.Timestamp(y,1,1)<=min(t['date'] for t in val)
        assert max(t['available'] for t in val)<cut
    m=fit_year(prior,year,'top2',True)
    base=json.loads((src/f'models/{year}_TOP2_CONTEXT.json').read_text())
    e=np.max(np.abs(np.array(base['theta'])-np.array(m['theta'])))
    assert m['penalty']==base['penalty']
    models[year]=m
    audit.append([year,len(prior),m['max_training_exit'],len(cv),m['inner_fits'],m['penalty'],e])
    print(audit[-1],flush=True)
(out/'fitted.json').write_text(json.dumps(models,default=str))
pd.DataFrame(audit,columns='anno gruppi ultima_uscita finestre_interne fit_interni penalita scarto_theta'.split()).to_csv(out/'fit.csv',index=False)
