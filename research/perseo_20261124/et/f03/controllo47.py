"""U47. Primo argomento ZIP dal commit 90621fcc563e3b99d5b8fb1524049b7f03f2ec14, secondo cartella risultati."""
from pathlib import Path
from hashlib import sha256
from zipfile import ZipFile
from tempfile import TemporaryDirectory
import sys,pandas as pd,numpy as np
z=Path(sys.argv[1]);out=Path(sys.argv[2])
assert sha256(z.read_bytes()).hexdigest()=='f3ca96bd03436758aa36dd928f1f39db8117695d4d1cb2b44fc7b408da1abccc'
rows=[]
with TemporaryDirectory() as tmp:
    with ZipFile(z) as f:f.extractall(tmp)
    root=Path(tmp)/'u47_robustezza'
    orig={}
    for line in (root/'MANIFEST_SHA256.txt').read_text().splitlines():
        h,n=line.split(None,1)
        assert sha256((root/n).read_bytes()).hexdigest()==h
        orig[n]=h
    rows.append(('manifesto',len(orig),0))
    res=root/'results'
    def read(n):return pd.read_csv(res/(n+'.csv'),float_precision='round_trip')
    allnav=pd.concat([read('NAV'),read('NAV_DECISIONE')])
    fields='market rule bps lag slip confirm'.split()
    values={k:g.set_index('date').nav for k,g in allnav.groupby(fields)}
    summary=read('TUTTI_CONTI')
    deltas=[]
    for _,q in summary.iterrows():
        p=values[tuple(q[fields])].loc[q.begin:q.end]
        assert p.index[0]==q.begin and p.index[-1]==q.end
        years=(pd.Timestamp(q.end)-pd.Timestamp(q.begin)).days/365.2425
        ret=p.iloc[-1]/p.iloc[0]-1.
        deltas.append([ret-q.ret,(1+ret)**(1/years)-1-q.cagr,(p/p.cummax()-1).min()-q.maxdd])
    for name,val in zip(('rendimento','CAGR','MaxDD'),np.max(np.abs(deltas),axis=0)):
        rows.append((name,len(deltas),val))
        assert val<1e-11
    # Il modulo core47 fornisce a questa analisi unicamente la cartella OUT.
    sys.path.insert(0,str(root))
    code=(root/'analyze47.py').read_text().replace('from core47 import OUT','')
    for s in ('INTERVALLI','PLACEBO_SINTESI','TUTTI_CONTI','QA_FINALE'):
        name='results/'+s+('.json' if s=='QA_FINALE' else '.csv')
        (root/name).unlink()
    ns={'OUT':res,'__name__':'controllo'}
    exec(code,ns);ns['main']()
    for n in ('INTERVALLI.csv','PLACEBO_SINTESI.csv','TUTTI_CONTI.csv','QA_FINALE.json'):
        eq=sha256((res/n).read_bytes()).hexdigest()==orig['results/'+n]
        rows.append((n,1,int(not eq)))
        assert eq
    print(len(values),len(allnav),rows)
pd.DataFrame(rows,columns=['controllo','numero','max_scarto_o_file_diversi']).to_csv(out/'u47.csv',index=False)
