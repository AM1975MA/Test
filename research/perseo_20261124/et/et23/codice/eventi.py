"""Verifica esplorativa su date interne ai piani. Legge solo gli input privati ET18."""
from pathlib import Path
from assi import *
import sys,hashlib
root=Path(sys.argv[1])
p=pd.read_csv('dati/piani.csv.gz',float_precision='round_trip')
events=[]
for m,g in p.groupby('market'):
    f=f'et18/dati/{m}.npz'
    assert hashlib.sha256((root/f).read_bytes()).hexdigest()+'  '+f in Path('INPUT.sha256').read_text()
    with np.load(root/f) as z:
        dt=pd.DatetimeIndex(z['dates']);nm=pd.Index(z['names']);cl=z['close'];op=np.where((z['volume']>0)&(z['open']>0),z['open'],np.nan)
    axes=assi(cl,False)['N'][:3]
    o=stato(*axes,0);b=stato(*axes)
    plans=sorted(g.date.unique())
    for k,date in enumerate(plans):
        s=g[g.date==date].reset_index(drop=True);ix=nm.get_indexer(s.ticker)
        assert ix.min()>=0 and s.slot.count()==2
        t=dt.get_loc(date);n=dt.get_loc(plans[k+1]) if k+1<len(plans) else len(dt)-1
        end=dt.get_loc(s.endM.iloc[0]) if pd.notna(s.endM.iloc[0]) else -1
        assert end==-1 or t<end<=n
        if end!=-1:n=end  # Si ferma anche al primo piano intermedio TR
        assert np.array_equal(o[t-1,ix],s.Oct) and np.array_equal(o[t-4,ix],s.prev)
        for i in range(t,n):
            code=10*o[i-4,ix]+o[i-1,ix]
            for a in np.flatnonzero(np.isin(code,[78,77,88])):
                j=ix[a];other=np.flatnonzero(s.slot.notna().values&(np.arange(len(s))!=a))
                held=pd.notna(s.slot.iloc[a]);f=other[0]
                rec=dict(market=m,plan=date,origin=dt[i].strftime('%Y-%m-%d'),sample='titolari' if held else 'altri',ticker=s.ticker.iloc[a],signal=code[a],zone=10*b[i-4,j]+b[i-1,j]==code[a],path=''.join(map(str,o[i-4:i,j])),direct=int(o[i-2,j]==7 and o[i-1,j]==8),other=s.ticker.iloc[f] if held else '',same=bool(held and code[f]==code[a]))
                for h,u in [('M',end),('5',i+5),('10',i+10),('21',i+21)]:
                    rec['ret'+h]=op[u,j]/op[i,j]-1 if i<u<len(dt) else np.nan
                    rec['other'+h]=op[u,ix[f]]/op[i,ix[f]]-1 if held and i<u<len(dt) else np.nan
                events.append(rec)
pd.DataFrame(events).to_csv('dati/letture.csv.gz',index=False,compression=dict(method='gzip',mtime=0))
