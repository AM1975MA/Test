from pathlib import Path
import tempfile,sys,os
p=Path(__file__).resolve().parent
sys.path.insert(0,str(p.parent/'W40'))
import verifica40 as a,stima40 as st,numpy as np,pandas as pd
def fits(path):
    row=st.go(path)
    name=path.name.replace('dati','pred')
    with np.load(st.Q/name) as b,np.load(a.Q/name) as c:
        for k in c.files:np.testing.assert_equal(b[k],c[k])
    return row
if __name__=='__main__':
    a.stato39.bank={m:a.w.mercato(m) for m in a.aree}
    a.ok_date={m:a.check(m) for m in a.aree}
    with tempfile.TemporaryDirectory() as td:
        a.stato39.Q=Path(td)
        rows=a.batch(a.replica)
        pd.testing.assert_frame_equal(pd.DataFrame(rows,columns=pd.read_csv(a.P/'provenienza.csv').columns),pd.read_csv(a.P/'provenienza.csv'))
        st.Q=Path(td)
        with st.mp.get_context('fork').Pool(int(os.getenv('JOBS',6))) as pool:
            z=pool.map(fits,sorted(st.S.glob("dati_*.npz")),chunksize=1)
    df=pd.read_csv(a.P/'stima.csv')
    pd.testing.assert_frame_equal(pd.DataFrame(z,columns=df.columns),df)
    assert len(rows)==len(z)==93
    df.merge(pd.read_csv(a.P/'provenienza.csv'),on=['area','gruppo']).to_csv(p/'verifica.csv',index=False)
    print('Verifica superata')
