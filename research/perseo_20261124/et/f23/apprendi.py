"""F23. Modelli sui rami di g, un file per area, composizione e ritardo."""
from rami import m,U,mo,e,G,eta,key,info,month,Path,np,S
from collettivo import etichette,prepara_gruppo
from stima import fit,valuta,scegli
from modelli import stato
import time,sys
def attendi(path):
    for _ in range(2400):
        if path.exists():return
        time.sleep(2)
    raise RuntimeError(path)
def main():
    groups=etichette(m)
    with np.load(f'sim17r/{m}_nav.npz') as gn:
      for g in (sys.argv[2:] or G):
        extra=prepara_gruppo(g,e,groups)
        for sc in ('c1','c2'):
            dest=U/f'{m}_{g}_{sc}_fit.npz'
            if dest.exists():continue
            base=U/f'{m}_{g}_{sc}_rami.npz'
            attendi(base)
            with np.load(base) as r:z,y=r['z'],r['y']
            age=eta(gn[key(g,sc,'g')]);bp=S[sc][2]
            x0,st=map(np.stack,zip(*(stato(e,row,age,bp) for row in z)))
            with np.load(f'sim22/{m}_{g}_{sc}_fit.npz') as r:
                np.testing.assert_array_equal(x0,r['x'])
                np.testing.assert_array_equal(st,r['st'])
            a=np.stack([extra(row) for row in z]);x=np.c_[x0,a[:,:-1]]
            model=fit(z,x,y,mo);qs=np.empty((len(x),7))
            for i,rec in enumerate(z):
                t=month[int(rec[0])]
                for j in range(6):
                    p=model['pred'][i,j]
                    if g=='FULL':np.testing.assert_allclose(valuta(x[i],t,j,model,y,x),p,rtol=0,atol=1.e-7)
                    qs[i,j]=scegli(st[i],p)
                qs[i,-1]=scegli(st[i],p,model['se'][t],True)
            if g=='FULL':
                for cut in (24,36,47,48,60,72):
                    mask=z[:,0]<mo[cut];out=y[mask].copy()
                    for r,h in enumerate([5,10,21,42,63]):out[z[mask,1]+h>mo[cut],r]=np.nan
                    test=fit(z[mask],x[mask],out,mo,cut)
                    for tag in model:
                        ref=model[tag][:cut] if tag in ('km','pick','count','se','coef') else model[tag][mask]
                        np.testing.assert_allclose(test[tag],ref,rtol=0,atol=1.e-8)
            tmp=dest.with_suffix('.tmp.npz')
            np.savez_compressed(tmp,x=x,st=st,peer=a[:,-1],scelte=qs,**model)
            tmp.replace(dest)
        info(g,'fit',len(z),int((a[:,-1]>0).sum()))
    info('OK')
if __name__=='__main__':main()
