"""Ricostruzione delle proposte di base dall'origine e verifica dei sette percorsi di W35B."""
from pathlib import Path
import tempfile,sys,inspect,os
rootF=Path(__file__).resolve().parent
if sys.argv[1]=='BP':
    sys.path.insert(0,str(rootF.parent/'W31'))
    import avvio as orig
    from avvio import *
    with tempfile.TemporaryDirectory() as d:
        orig.pd31=Path(d)
        setup();setup_market();AA.bank={}
        for m in M:
            z=model.market(m);l=C.raw[m][1];o=C.raw[m][3]
            hs=np.flatnonzero(~z.days.to_period('M').duplicated())[:-1]+1+o
            AA.bank[m]=[AA.allarga(l[h-127:h],K.feats[m][i]) for i,h in enumerate(hs)]
        rows=sum(pool(retro),[])
        for g,m,*_ in rows:
            name=f'seg_{g}_{m}.npz'
            with np.load(Path(d)/name) as ar,np.load(rootF.parent/'W31'/'privato'/name) as ref:
                for k in ref.files:np.testing.assert_equal(ar[k],ref[k])
        a=pd.read_csv(rootF.parent/'W31/avvio.csv')
        b=pd.DataFrame(rows,columns=a.columns)
        pd.testing.assert_frame_equal(a,b)
        assert len(a)==93 and a.distacco.min()>=5
        a.to_csv(rootF/'origine.csv',index=False)
else:
    sys.path.insert(0,str(rootF.parent/'W35'))
    from supplemento35 import *
    # Limitare la ripetizione alle regole iniziali e all'esecuzione centrale.
    code=inspect.getsource(single).split('    data=[];coverage=')[0]+"""
    vals=[]
    for k in names:
        v,f,lim,er,_=run(m,k,book[k],0,end,'cap_rit',{})
        assert keep_all(z,f)
        assert hashlib.sha256(v.tobytes()+f.tobytes()).hexdigest()==verify.loc[m,g,k]
        vals.append(v)
    np.savez_compressed(rootF/'privato'/f'w35b_{g}_{m}.npz',v=vals)
"""
    exec(code,globals())
    def start(t):single(*t)
    mot.mot.s.setup_market()
    verify=pd.read_csv(q/'universiB.csv.gz').query('scenario=="cap_rit"').set_index(['area','gruppo','metodo']).impronta
    with mp.get_context('fork').Pool(int(os.getenv('JOBS',4))) as pool:
        pool.map(start,[(m,g) for m in aree for g in gruppi])
    print('W35B',len(verify))
