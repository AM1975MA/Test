from pathlib import Path
src=Path('W03/unica.py').read_text()
def change(a,b):
 global src
 assert src.count(a)==1,a
 src=src.replace(a,b)
change("m=os.environ['AREA']","m='TR'")
change("def run(ix,pairs,sc='base',end=None):","def run(ix,pairs,sc='base',end=None,style='U',scale=None):")
change("    ids,w,mode=targets(ix,pairs,n)",'''    plain=style=='P'
    if plain:
        ids=np.full((n,2),c,dtype='i8');w=np.zeros((n,2));mode=np.zeros(n,'u1')
        k=np.searchsorted(ix,np.arange(ix[0],n),side="right")-1
        ids[ix[0]:]=pairs[k]
        w[ix[0]:]=np.asarray(scale)[k]
    else:
        ids,w,mode=targets(ix,pairs,n)
        if scale is not None:
            k=np.searchsorted(ix,np.arange(ix[0],n),side="right")-1
            w[ix[0]:]*=np.asarray(scale)[k,None]
    dist=np.ones_like(fixed) if plain else fixed
    cap=np.ones(n) if plain else q["g"]
    assert np.isfinite(w).all() and (w>=0).all() and w.sum(1).max()<=1.0000001''')
change("fixed.ctypes.data,2,1,1,0,q['g'].ctypes.data,2*lag,1,1,","dist.ctypes.data,2,1,1,0,cap.ctypes.data,2*lag,1,int(not plain),")
change("fac.ctypes.data,0,None,None,0)","fac.ctypes.data,int(plain),None,None,0)")
change("    assert (ii<c).all()",'''    if plain:assert not st.any()
    assert (ii<c).all()''')
change("    return nav,f,rec",'''    rec.update(esposizione=np.mean(invested[ix[0]:]/nav[ix[0]+1:]),turnover=abs(amounts).sum()/nav[ix[0]:].mean())
    return nav,f,rec''')
Path('et209/motore.py').write_text(src)
