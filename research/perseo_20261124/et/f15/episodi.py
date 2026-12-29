"""Solo esiti ex post. Compara decisioni, rendimenti forti e sensibilità al ritardo per TR."""
from pathlib import Path
import numpy as np,pandas as pd,sys
from criteri import G,S
assert __debug__
Z,W,D,L,A,O=map(Path,sys.argv[1:7]);O.mkdir(parents=True,exist_ok=True)
def write(name,d):
    pd.DataFrame(d).to_csv(O/(name+'.csv'),index=False,float_format='%.11g')
def comp(x):return 100*np.expm1(np.log1p(x/100).sum())
r=pd.read_csv(A/'mensili.csv')
v=[];tab=[];al=[];u=[];acts=[]
for m in ['TR','USA','EU']:
    with np.load(Z/f'{m}_nav.npz') as vz,np.load(W/f'{m}_nav.npz') as vw,np.load(D/f'{m}_nav.npz') as vd,np.load(Z/f'{m}_piani.npz') as pz,np.load(D/f'{m}_piani.npz') as pd1:
        days=vz['days'];mo=np.flatnonzero(~pd.DatetimeIndex(days).to_period('M').duplicated())
        mr=r[r.area==m].reset_index(drop=True);strong=mr.forte.to_numpy(bool)
        for g in G:
            q0=pz[g+'_Z_q'];q1=pd1[g+'_h_q'];hit=(q0!=q1).any(1)
            assert np.all(q1[:,0]==q0[:,0]) and np.all(q1[hit,1]==q0[hit,1]-.25)
            fw=pd.read_csv(D/f'{m}_decisioni.csv');fw=fw[fw.gruppo==g]
            f=pd.read_csv(W/f'{m}_decisioni.csv');f=f[f.gruppo==g]
            for t,st in enumerate(mo[:-1]):
                assert (hit[st:mo[t+1]]).sum()==int(fw.iloc[t].h)
            acts.append(dict(area=m,gruppo=g,durata=int(fw.a.sum()),rientro=int(fw.b.sum()),riduzione_indice=int(fw.h.sum()),
                interventi_h=int((hit[:-1]&~np.r_[False,hit[:-2]]).sum()),p_sceglie_h=int((fw.p=='h').sum()),P_sceglie_Z=int((f.P=='Z').sum()),p_sceglie_Z=int((fw.p=='Z').sum())))
            if g!='FULL':continue
            for sc in S:
                mat={};prefix=f'lungo_FULL_{sc}_'
                for k,src in [('Z',vz),('D',vw),('P',vw),('p',vd),('h',vd)]:
                    a=src[prefix+k];b=a[mo]
                    x=100*(b[1:]/b[:-1]-1);mat[k]=x
                    if sc=='c1':np.testing.assert_allclose(x,mr[k],rtol=0.,atol=1.e-7)
                for t in range(82):
                    rec=dict(area=m,scenario=sc,mese=mr.mese[t],forte=int(strong[t]),giorni_h=int(fw.iloc[t].h),
                        **{k:val[t] for k,val in mat.items()},delta_h=mat['h'][t]-mat['Z'][t],delta_D=mat['D'][t]-mat['Z'][t])
                    if strong[t]:al.append(rec)
                    if 24<=t<47:v.append(rec)
                segment=(np.arange(82)>=24)&(np.arange(82)<47)&~strong
                for k in ['D','P','p','h']:
                    for t in np.flatnonzero(segment):
                        ii=segment.copy();ii[t]=False
                        u.append(dict(area=m,scenario=sc,regola=k,escluso=mr.mese[t],delta_residuo=comp(mat[k][ii])-comp(mat['Z'][ii])))
                for k in ['D','P','p','h']:
                    d=np.log1p(mat[k]/100)-np.log1p(mat['Z']/100)
                    for tag,mask in [('mesi_h',segment&(fw.h.values>0)),('altri',segment&(fw.h.values==0)),('forti',strong),('intero',np.ones(82,bool))]:
                        tab.append(dict(area=m,scenario=sc,regola=k,insieme=tag,n=mask.sum(),delta_log=100*d[mask].sum(),
                             fattore_relativo=100*np.exp(d[mask].sum()),saldo_Z=comp(mat['Z'][mask]),saldo=comp(mat[k][mask])))
write('episodi_forti',al);write('stallo',v);write('rimozione',u);write('attribuzione',tab);write('azioni',acts)
print('OK')
