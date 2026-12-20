"""Ricalcolo da barre troncate e alterate. I file nativi a monte sono input versionati."""
from freeze import *
import sys
def verify(m):
    d=source(m)
    base=read('predictions');base=base[base.m==m].reset_index(drop=True)
    cuts=['2024-06-14','2025-06-30']+[d['nav'].index[d['nav'].index>=str(y)+'-01-01'][0] for y in range(2024,2027)]
    checks=[]
    for end in cuts:
        for alter in [False,True]:
            dd=prefix(d,end,alter);x=build(dd)
            ref=base.loc[base.date<=end].reset_index(drop=True)
            if len(ref):
                p,h,c=go(dd,x,end)
                pd.testing.assert_frame_equal(p,ref,rtol=0,atol=1.e-10,check_dtype=False)
                err=float((p.p3-ref.p3).abs().max()) if p.available.any() else 0
            else:
                assert not len(x[x.date>=START]);err=0.
            checks.append(dict(m=m,date=end,extreme=alter,n=len(ref),err=err))
    save(checks,'prefix_'+m+'.csv')
    print(m,len(checks),'prefissi controllati',flush=True)
if __name__=='__main__':verify(sys.argv[1])
