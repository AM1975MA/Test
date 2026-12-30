"""F19 – anche la parte g viene congelata con le stime originali di F17."""
import os
for v in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS','NUMEXPR_NUM_THREADS'): os.environ[v]='1'
import numpy as np
from pathlib import Path
import csv
assert __debug__
def main():
    rows=[]
    for m in ['TR','USA','EU']:
        with np.load(f'sim8/{m}_mercato.npz') as e:
            op,pc,ok,div,mo=[e[x] for x in ('op','pc','ok','div','mo')]
        for g in ['FULL']+[f'{i:02d}{s}' for i in range(1,16) for s in 'AB']:
            with np.load(f'sim17r/{m}_{g}_fit.npz') as z:d=dict(z)
            h,k,j=d['legs'][:,:3].T.astype(int)
            assert np.array_equal(k,h+1) and np.array_equal(k,d['k']) and np.array_equal(h,d['h'])
            assert np.array_equal(d['legs'][:,3],d['turn']) and np.all(np.diff(k)>=0)
            valid=ok[k,j]&ok[k+1,j]&(op[k,j]>0)&(op[k+1,j]>0)
            v=(op[k+1,j]+div[k+1,j]-op[k,j])/pc[k,j]
            v[~valid]=np.nan
            np.testing.assert_array_equal(v,d['y'][:,0])
            x=d['x'];cand=np.full((len(k),4),np.nan);sel=np.full(82,-1)
            pred=np.full_like(v,np.nan)
            cutoff=99999;score=0.;active=0
            for t,first in enumerate(mo[:-1]):
                tr=np.flatnonzero(valid&(k+1+5<=first))
                old=tr[np.isfinite(cand[tr,0])][-60:]
                assert np.array_equal(d['count'][t],[len(tr),len(old),k[tr[-1]]+1 if len(tr) else -1])
                if len(tr):cutoff=min(cutoff,first-k[tr[-1]]-1)
                if len(tr)<24:
                    assert np.isnan(d['coeff'][t,:,0]).all()
                    continue
                active+=1
                beta=np.zeros((4,x.shape[1]))
                beta[0,0]=v[tr].mean()
                for i,lam in enumerate((100.,10.,30.),1):
                    w=np.ones(len(tr)) if i<3 else 2.**((k[tr]-first)/252.)
                    a=np.vstack([w[:,None]*x[tr],np.sqrt(lam)*np.eye(x.shape[1])[1:]])
                    b=np.r_[w*v[tr],np.zeros(x.shape[1]-1)]
                    beta[i]=np.linalg.lstsq(a,b,rcond=None)[0]
                cur=(h>=first)&(h<mo[t+1])
                cand[cur]=x[cur]@beta.T
                if len(old)<12:bt=beta.mean(axis=0)
                else:
                    loss=np.square(cand[old]-v[old,None]).mean(axis=0)
                    sel[t]=np.flatnonzero(loss<=loss.min()+1e-12)[0]
                    bt=beta[sel[t]]
                score=max(score,np.abs(bt-d['coeff'][t,:,0]).max())
                pred[cur]=x[cur]@bt
            np.testing.assert_array_equal(sel,d['sel'][:,0])
            np.testing.assert_allclose(pred,d['pred'][:,0],equal_nan=True,atol=2e-12,rtol=0.)
            err=np.nanmax(np.abs(pred-d['pred'][:,0]))
            assert score<2e-12 and cutoff>=5
            rows.append(dict(area=m,gruppo=g,esempi=len(k),validi=valid.sum(),mesi_attivi=active,
                 mesi_con_selezione=(sel>=0).sum(),embargo_min=cutoff,max_beta=score,max_previsioni=err))
    with open(Path(__file__).with_name('ereditato.csv'),'w',newline='') as f:
        writer=csv.DictWriter(f,rows[0].keys());writer.writeheader();writer.writerows(rows)
    print(len(rows),sum(r['mesi_attivi'] for r in rows),max(r['max_previsioni'] for r in rows),max(r['max_beta'] for r in rows))
if __name__=='__main__':main()
