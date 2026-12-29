"""Esiti delle stime e attribuzioni. Si esegue a conti chiusi, non genera piani."""
import numpy as np,pandas as pd,sys
from pathlib import Path
from criteri import G
B,U,V,W,O=map(Path,sys.argv[1:6])
root=Path(__file__).parent
def save(df,k):pd.DataFrame(df).to_csv(O/(k+'.csv'),index=False,float_format='%.10g')
areas=['TR','USA','EU']
sens=[];checks=[];mov=[];log=[];confronto=[];events=[]
for m in areas:
    for folder,label in [('verifica_conto','principale'),('controllo_stallo','parita'),('controllo_rientri','rientro')]:
        p=pd.read_csv(root/folder/f'conti_{m}.csv')
        assert len(p)==128 and p.errori.sum()==0
        checks.append(dict(area=m,prova=label,conti=p.conti.sum(),saldi=p.saldi.sum(),ordini=p.ordini.sum(),errori=p.errori.sum(),scarto=p.errore_max.max()))
    d=pd.read_csv(U/f'{m}_decisioni.csv');q=pd.read_csv(U/f'{m}_previsioni.csv')
    r=pd.read_csv(V/f'{m}_decisioni.csv')
    for g in G:
        a=q[(q.gruppo==g)&(q.frequenza=='m')].set_index('t')
        b=q[(q.gruppo==g)&(q.frequenza=='w')].dropna(subset=['esito0','p0'])
        f=d[d.gruppo==g].set_index('t');fs=r[r.gruppo==g].set_index('t')
        ok=a.p0.notna();t=a.index[ok];ordinary=a.loc[t,'esito0']==1;cond=f.loc[t,'regime']==1;strict=fs.loc[t,'regime']==1
        assert np.all(~strict|cond)
        def mse(df,j=0,base='p'):return ((df[base+str(j)]-df['esito'+str(j)])**2).mean()
        common=a.dropna(subset=['p2','p1','esito2'])
        ch=dict(area=m,gruppo=g,emesse=len(t),ordinarie=ordinary.sum(),forti=(~ordinary).sum(),autorizzate=cond.sum(),
                ord_ok=(ordinary&cond).sum(),forti_err=(~ordinary&cond).sum(),strette=strict.sum(),forti_err_strict=(~ordinary&strict).sum(),
                pari=(cond&~strict).sum(),brier=mse(a),brier_base=mse(a,0,'base'),settimane=len(b),
                brier_w=mse(b),brier_w_base=mse(b,0,'base'),comuni=len(common),
                rmse_tutti=100*mse(common,1)**.5,rmse_ord=100*mse(common,2)**.5,
                segno_tutti=100*((common.p1>0)==(common.esito2>0)).mean(),segno_ord=100*((common.p2>0)==(common.esito2>0)).mean(),
                segnali_D=f.D.sum(),segnali_V=f.V.sum(),mesi_rientro=(f.h1>=0).sum())
        sens.append(ch)
        with np.load(U/f'{m}_{g}_fit.npz') as z:
            p0=z['m_pred'];h=z['m_h'];prob,ex,excond,ip,tp=p0.T
            trend=z['m_x'][:,5]==1
            allow=(prob+1.e-12>=np.maximum(.75,z['m_base'][:,0]))&np.isfinite(prob)
            ref={'B':trend&(ex>.0025),'R':trend&(excond>.0025),'D':~trend&allow&(tp<-.0025),'V':allow&trend&(ip>.0025)}
            ref.update(A=allow&ref['B'],C=allow&ref['R'],regime=allow)
            np.testing.assert_array_equal(a.h,h)
            for k,v in ref.items():
                np.testing.assert_array_equal(f.loc[a.index,k],v.astype(int));assert not f.loc[~f.index.isin(a.index),k].any()
    allm=pd.read_csv(O/'mensili.csv').query("area==@m").set_index('t')
    for folder in [root/'sensibilita',root/'rientri']:
        other=pd.read_csv(folder/'mensili.csv').query('area==@m').set_index('t')
        for k in other.columns:
            if k not in allm:allm[k]=other[k]
            else:np.testing.assert_array_equal(allm[k],other[k])
    with np.load(B/f'{m}_piani.npz') as tf,np.load(U/f'{m}_nav.npz') as nv:
        tplan=[tf['FULL_T_'+k] for k in ('ids','w','q')]
        mo=np.flatnonzero(~pd.DatetimeIndex(nv['days']).to_period('M').duplicated())
    for fi,ls in [(U,list('BACRSDVWEULPGN')),(V,'CS VS WS ES LS PS PM'.split()),(W,list('JKXYZ'))]:
        with np.load(fi/f'{m}_piani.npz') as z:
            for k in ls:
                i,v,x=[z['FULL_'+k+'_'+tag] for tag in ('ids','w','q')]
                sel=((i!=tplan[0])&((v>0)|(tplan[1]>0))).any(1)
                diff=sel|(x!=tplan[2]).any(1)|(v!=tplan[1]).any(1)
                cnt=np.array([diff[a:b].sum() for a,b in zip(mo,mo[1:])])
                mov.append(dict(area=m,regola=k,giorni=cnt.sum(),mesi=(cnt>0).sum(),ord47=((cnt>0)&(allm.forte==0)&(allm.index<47)).sum(),
                    mesi_forti=((cnt>0)&(allm.forte==1)).sum(),variante_1=(i[:,0]!=tplan[0][:,0]).sum()))
                assert not (i[:,0]!=tplan[0][:,0]).any()
                for j,u in enumerate(cnt):
                    if u:events.append(dict(area=m,regola=k,mese=allm.mese[j],forte=allm.forte[j],giorni=u,delta_F=allm[k][j]-allm.F[j],delta_T=allm[k][j]-allm['T'][j]))
    for k in ['T','Q','F','P','C','W','PM','PS','J','K','X','Y','Z']:
        strong=allm.forte.astype(bool).values
        for tag,test in [('prima',np.arange(82)<47),('dopo',np.arange(82)>=47),('tutto',np.arange(82)>=0)]:
            v=np.log1p(allm[k].values/100);ctrl=np.log1p(allm.F.values/100)
            sc=test&strong;ord0=test&~strong
            migliore=np.argmax(np.where(ord0,v-ctrl,-np.inf))
            rem=ord0&(np.arange(82)!=migliore)
            def tot(y):return 100*np.expm1(sum(y))
            confronto.append(dict(area=m,regola=k,periodo=tag,n_ord=ord0.sum(),ord=tot(v[ord0]),forti=tot(v[sc]),
                 rapporto_forti_F=100*np.exp(sum(v[sc]-ctrl[sc])),minimo_forte=100*np.expm1(v[sc].min()),
                 migliore=allm.mese[migliore],vantaggio_senza=tot(v[rem])-tot(ctrl[rem]),media_delta=100*np.mean(v[ord0]-ctrl[ord0])))
    allm['area']=m;log.append(allm.reset_index())
save(sens,'previsione');save(checks,'contabilita');save(mov,'interventi');save(confronto,'contributi')
save(events,'cambi');save(pd.concat(log),'sintesi_mesi')
