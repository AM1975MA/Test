from pathlib import Path
import os
import pickle
import sys
import warnings
import pandas as pd

project = Path(os.environ.get('PERSEO_PROJECT',Path(__file__).resolve().parents[1])).resolve()
work = Path(os.environ['PERSEO_WORK']).resolve()
sys.path.insert(0,str(project/'u109'))
import prova
from prova import market
from selezione import CUT

def prepare(name, inputs):
    rule = 'INTRAMESE' if name == 'TR' else 'SOSTITUTO'
    cache = work/'corrette'
    macro = market.macro(inputs, cache)
    for label, end in [('full',market.LAST), ('prefix',CUT)]:
        print(name,label,'preparazione',flush=True)
        with warnings.catch_warnings():
            warnings.simplefilter('ignore',RuntimeWarning)
            plans,_,_ = prova.build(name,cache,inputs,end)
        plan = plans[rule]
        m = market.prepare(name,cache,macro.loc[:end],end=end,plans=plan)
        assert m.reserve.target.eq(1).all()
        tapes,_ = prova.build_tapes(m)
        with (work/f'{name}_{label}.pkl').open('wb') as handle:
            pickle.dump((m,tapes['CONTROLLO']),handle,protocol=5)
        print(name,label,'pronto',flush=True)

if __name__ == '__main__':
    prepare(sys.argv[1],Path(sys.argv[2]))
