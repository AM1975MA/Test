"""Esame appaiato delle scelte interne e durata osservata nei conti esterni."""
import numpy as np,pandas as pd,sys
from pathlib import Path
from criteri import G,S
from modelli import train,politica
out=Path('f19/risultati')
def save(rows,name):
    pd.DataFrame(rows).to_csv(out/(name+'.csv'),index=False,float_format='%.10g')
def avg(x):
    return float(np.mean(x)) if len(x) else np.nan
diag=[];cl=[];logs=[];ac=[];cov=[]
for m in sys.argv[1:] or ['TR','USA','EU']:
    with np.load(f'sim8/{m}_mercato.npz') as e:
        mo=e['mo'];days=e['days']
    with np.load(f'sim3/{m}_nav.npz') as w:
        ref=w['lungo_FULL_c1_H'][mo]
    st=ref[1:]/ref[:-1]>=1.1
    for sc in ['c1','c2']:
        with np.load(f'sim19/{m}_FULL_{sc}_fit.npz') as d:
            z=d['z'];x=d['x'];y=d['y'];p=d['pred'];h,k,a,b=z[:,:4].astype(int).T
            fam=d['fam'];sector=d['sector'];fee=d['fees'];dur=d['dur']
            ok=np.isfinite(p[:,0,0])&np.isfinite(y[:,0]);t=np.searchsorted(mo,k,'right')-1
            base=d['base'];choice=d['selection']
            for side,j in enumerate((a,b)):
                matched=[];other=[];same=[]
                for idx in np.where(ok)[0]:
                    tr=(k+15<=mo[np.searchsorted(mo,h[idx],'right')-1])&ok
                    earlier=j[tr];v=j[idx]
                    same.append(np.any(earlier==v))
                    matched.append(np.any((fam[earlier]==fam[v])&(fam[v]>=0)))
                    other.append(np.any((fam[earlier]==fam[v])&(fam[v]>=0)&(earlier!=v)))
                cov.append(dict(area=m,scenario=sc,lato=['uscita','ingresso'][side],eventi=len(k),maturi=np.isfinite(y[:,0]).sum(),
                    previsti=ok.sum(),settore=sector[j[ok]].sum(),famiglia=((fam[j[ok]]>=0)&~sector[j[ok]]).sum(),senza=(fam[j[ok]]<0).sum(),
                    identita_precedente=sum(same),gruppo_precedente=sum(matched),altro_etf_nel_gruppo=sum(other)))
            G0,I,F=p.transpose(1,0,2)
            decyz={'R':np.full(len(k),2),'D':2*(G0[:,0]>0),'C':2*(G0[:,2]>0),'I':2*(I[:,2]>0),
                   'F':2*(F[:,2]>0),'W':2*(F[:,5]>0),'A':np.column_stack([np.zeros(len(k)),F[:,4:]]).argmax(1)}
            def ext(arr):return np.column_stack([np.zeros(len(arr)),arr])
            for tag,mask in [('tutte',ok),('ord22',ok&(t>=24)&(t<47)&~st[t]),('ord44',ok&(t<47)&~st[t]),('forti',ok&st[t]),('dal2024',ok&(t>=48))]:
                j=np.where(mask)[0];n=len(j)
                if n==0:continue
                meta=dict(area=m,scenario=sc,periodo=tag,n=n)
                for i,col in enumerate(('lordo','netto1','netto3','netto5','peso1','peso3','peso5')):
                    rmse=lambda ar:10000*np.mean((ar[j,i]-y[j,i])**2)**.5
                    diag.append(dict(**meta,obiettivo=col,rmse_media=rmse(base),rmse_globale=rmse(G0),rmse_etf=rmse(I),rmse_famiglia=rmse(F),
                        usi_ridge=(choice[np.searchsorted(mo,h[j],'right')-1,0,i]>0).sum(),
                        usi_etf=(choice[np.searchsorted(mo,h[j],'right')-1,1,i]>0).sum(),usi_famiglia=(choice[np.searchsorted(mo,h[j],'right')-1,2,i]>0).sum()))
                prev=np.zeros(n,int)
                for name,act in list(decyz.items())+[('fissa1',np.ones(len(k),int)),('fissa5',np.full(len(k),3,int))]:
                    u=act[j];net=ext(y[:,1:4])[j,u];cost=ext(fee)[j,u];span=ext(dur)[j,u]
                    net3=y[j,2]
                    cl.append(dict(**meta,regola=name,rinvii=(u>0).sum(),diverso_da_precedente=(u!=prev).sum(),attese_vincenti=(net>1e-12).sum(),
                        attese_perdenti=(net< -1e-12).sum(),attese_neutre=((u>0)&(abs(net)<=1e-12)).sum(),
                        saldi_bp=10000*avg(net),mediana_bp=10000*np.median(net),risparmio_bp=10000*avg(cost),mercato_bp=10000*avg(net-cost),
                        sedute=avg(span[u>0]),migliore_bp=10000*net.max(),peggiore_bp=10000*net.min(),senza_migliore_bp=10000*avg(np.delete(net,net.argmax())),
                        uscita_forte=(x[j,15]>=1.25).sum(),ingresso_forte=(x[j,16]>=1.25).sum()))
                    prev=u
    with np.load(f'sim19/{m}_azioni.npz') as az,np.load(f'sim19/{m}_attese.npz') as at:
        for sc in S:
            for name in 'RDCIFWAP':
                kk=f'lungo_FULL_{sc}_{name}'; z=az[kk]; he=at[kk]
                k=z[:,1].astype(int);t=np.searchsorted(mo,k,'right')-1
                end=np.minimum(np.r_[k[1:],mo[-1]],k+z[:,-1].astype(int))
                spans=np.searchsorted(he,end)-np.searchsorted(he,k)
                assert spans.sum()==len(he)
                for tag,mask in [('tutte',t>=0),('ord22',(t>=24)&(t<47)&~st[t]),('ord44',(t<47)&~st[t]),('forti',st[t]),('dal2024',t>=48)]:
                    a=z[mask,-1];eff=spans[mask];yes=a>0
                    ac.append(dict(area=m,scenario=sc,regola=name,periodo=tag,occasioni=len(a),rinvii=yes.sum(),
                         proposti_1=(a==1).sum(),proposti_3=(a==3).sum(),proposti_5=(a==5).sum(),
                         sedute_totali=eff.sum(),media_scelta=avg(a[yes]),media_effettiva=avg(eff[yes]),abbreviati=(eff<a).sum()))
    print(m,flush=True)
save(ac,'attese');save(diag,'errori');save(cl,'deviazioni');save(cov,'copertura')
