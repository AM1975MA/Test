"""Diagnosi descrittiva successiva. Nessun nuovo parametraggio."""
import pandas as pd,numpy as np
from pathlib import Path
src=pd.read_csv('s4/summary.csv')
rows=[];loss=[];counts=[];correction=[]
for m in ['TR','USA','EU']:
    r=np.load('priv2/'+m+'.npz');mask=r['bits'][-1];groups=list(r['groups'])
    z=np.load('priv4/'+m+'.npz');y=np.load('priv3/y'+m+'.npy');up=y>0;ex=np.isfinite(y)&(abs(y)>=.03)
    calls=z['calls'];labels=z['labels'];prev=z['prev'];month=z['keys'][:,1];hit=calls>0
    for g in ['A2_dec','cat','common','O_dec','O_10','F7']:
        sel=ex&((mask&(1<<groups.index(g)))!=0);ok=sel&(prev>=0)&sel[prev]
        fixed=ok&(up==up[prev]);change=ok&~fixed
        for i,k in enumerate(labels[:-1]):
            right=hit[:,i]==up
            moved=hit[:,i]!=hit[prev,i]
            ref=src[(src.m==m)&(src.g==g)&(src.method==k)].iloc[0]
            grow=(fixed&moved&right).sum()
            drop=(fixed&moved&~right).sum()
            assert drop+grow==ref['false']
            assert (change&moved&right).sum()==ref.both_right
            n=(moved&ok).sum()
            # Riferimento descrittivo indipendente dalla verità, a pari numero di cambi.
            expected=n*change.sum()/ok.sum() if ok.sum() else np.nan
            rows.append(dict(m=m,g=g,model=k,stable=fixed.sum(),false=drop+grow,repair=grow,harm=drop,stuck_wrong=(fixed&~moved&~right).sum(),
             stuck_right=(fixed&~moved&right).sum(),rev=change.sum(),exact=(change&moved&right).sum(),opposite=(change&moved&~right).sum(),
             missed_new_wrong=(change&~moved&~right).sum(),missed_new_right=(change&~moved&right).sum(),
             switches=n,expected_hits=expected,observed_hits=(moved&change).sum()))
        h=hit[:,4];b=hit[:,2];s=hit[:,0]
        for base,name in [(b,'B'),(s,'S')]:
            for typ,q in [('same',fixed),('flip',change)]:
                both=q&(base!=base[prev]);lost=both&(h==h[prev]);gained=q&(base==base[prev])&(h!=h[prev])
                loss.append(dict(m=m,g=g,base=name,truth=typ,removed=lost.sum(),removed_correct_now=(lost&(base==up)).sum(),
                 removed_incorrect_now=(lost&(base!=up)).sum(),added=gained.sum(),added_correct_now=(gained&(h==up)).sum()))
        # Conteggio degli esiti singoli nelle righe in cui la memoria modifica B.
        altered=sel&(h!=b);correction.append(dict(m=m,g=g,n=sel.sum(),altered=altered.sum(),
          repaired=(altered&(h==up)).sum(),spoiled=(altered&(b==up)).sum(),positive=(sel&h).sum()))
df=pd.read_csv('priv4/panieri.csv')
for (m,g),d in df.groupby(['m','g']):
    u=d.set_index(['method','basket'])[['BA','F','T']]
    for method in ['H10','H20','H30','C','S20','R20']:
        a=u.loc[method]
        ds=a-u.loc['S'];db=a-u.loc['B']
        ok=ds.notna().all(axis=1)&db.notna().all(axis=1)
        def meets(x):return (x.F<0)&(x.BA>=-2)&(x['T']>=-5)
        counts.append(dict(m=m,g=g,method=method,complete=ok.sum(),point_all=(ok&meets(ds)&meets(db)).sum(),
        lower_F_both=(ok&(ds.F<0)&(db.F<0)).sum(),lower_T_both=(ok&(ds['T']<0)&(db['T']<0)).sum()))
for name,x in [('corrections',rows),('lost',loss),('joint',counts),('altered',correction)]:
    pd.DataFrame(x).to_csv('s4/'+name+'.csv',index=False,float_format='%.9g')
