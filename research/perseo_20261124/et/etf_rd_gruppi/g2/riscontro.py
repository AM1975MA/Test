"""Riscontro degli input ricostruiti TR contro gli originali senza importare i risultati nel calcolo."""
from base import *
from zipfile import ZipFile
from io import BytesIO
A=Path(sys.argv[1])
rows=[]
for j in ['7','8','9','10','11','12','13','13r']:
    j0=int(j.rstrip('r'));file=A/f'Perseo_F{j0:02}.zip';sim='3' if j=='7' else j
    for cat in ['nav','ordini','piani','FULL_fit']:
        path=Q/f's{j}/TR_{cat}.npz'
        if not path.exists():continue
        origin=A/'Perseo_F11_stime.zip' if j=='11' and cat=='FULL_fit' else file
        with ZipFile(origin) as arc:
            ori=BytesIO(arc.read(f'sim{sim}/TR_{cat}.npz'))
        with np.load(path) as a,np.load(ori) as b:
            count=diff=total=0;worst=0.
            for k in a.files:
                if k=='days':continue
                x=a[k];y=b[k]
                assert x.shape==y.shape
                count+=1;total+=x.size
                if x.dtype.kind=='f':
                    mx=np.nanmax(abs(x-y),initial=0)
                    worst=max(worst,mx)
                    if cat=='FULL_fit':np.testing.assert_allclose(x,y,rtol=0,atol=2e-10,equal_nan=True)
                    else:np.testing.assert_array_equal(x,y)
                else:np.testing.assert_array_equal(x,y)
                if x.tobytes()!=y.tobytes():diff+=1
            rows.append(dict(stadio=j,oggetto=cat,matrici=count,elementi=total,byte_diversi_matrici=diff,max_scarto=worst))
            print(j,cat,count,total,diff,worst,flush=True)
save(rows,'monte')
