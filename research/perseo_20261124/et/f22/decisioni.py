"""Esame di eventi singoli con stati identici e frazioni alternative a dieci aperture."""
import numpy as np,pandas as pd,sys
from pathlib import Path
from criteri import G,S
from modelli import NUOVE
out=Path('f22/risultati')
def write(a,n,priv=False):pd.DataFrame(a).to_csv((out if not priv else Path('sim22'))/(n+'.csv'),index=False,float_format='%.10g')
def az(q):return np.where(q==1,0,np.where(q==0,1,2))
def non_overlap(k,mask):
    take=np.zeros(len(k),bool);start=0
    for i in np.flatnonzero(mask):
        if k[i]>=start:take[i]=True;start=k[i]+10
    return take
def shuffle(k,q,r):
    # All'interno di ciascun anno si conservano le numerosità delle tre azioni.
    rng=np.random.default_rng(20261212);sums=np.zeros(12000);mu=0.
    for year in np.unique(k):
        j=np.flatnonzero(k==year)
        loc=r[j];u=az(q[j])
        mu+=np.sum(loc.mean(0)*np.bincount(u,minlength=3))
        ix=np.argsort(rng.random((len(sums),len(u))),axis=1)
        sums+=loc[np.arange(len(j))[None,:],u[ix]].sum(1)
    z=sums/len(q);v=r[np.arange(len(q)),az(q)].mean()
    return dict(casuale=mu/len(q),sopra_caso=v-mu/len(q),q025=np.quantile(z,.025),q975=np.quantile(z,.975),p_perm=(1+(z>=v-1e-10).sum())/12001)
def sintesi(mask,meta,prezzo,fees,q,simula=False):
    if not mask.any():return
    j=np.flatnonzero(mask);u=q[j];r=prezzo[j];f=fees[j];ind=az(u)
    a=r[np.arange(len(j)),ind];cf=f[np.arange(len(j)),ind]
    v=np.max(r,axis=1);buono=a>=v-1.e-7
    z=dict(**meta,n=len(j),fermo=int((u==0).sum()),meta=int((u==.5).sum()),tutto=int((u==1).sum()),
        media_pct=100*u.mean(),delta_netto_pb=a.mean(),risparmio_pb=cf.mean(),delta_prima_spese_pb=(a-cf).mean(),
        vs_fermo_pb=(a-r[:,1]).mean(),vs_meta_pb=(a-r[:,2]).mean(),giusto=buono.sum(),rimpianto_pb=np.mean(v-a),
        fermo_medio_pb=r[:,1].mean(),meta_media_pb=r[:,2].mean(),
        fermo_meglio=(r[:,1]>np.maximum(r[:,0],r[:,2])+1.e-7).sum(),
        meta_meglio=(r[:,2]>np.maximum(r[:,0],r[:,1])+1.e-7).sum(),
        tutto_meglio=(r[:,0]>np.maximum(r[:,1],r[:,2])+1.e-7).sum(),
        cambio_supera_fermo=(r[:,1]<-1.e-7).sum(),fermo_supera_cambio=(r[:,1]>1.e-7).sum(),
        trattenere_aiuta=(a>1.e-7).sum(),trattenere_nuoce=(a< -1.e-7).sum(),
        delta_min_pb=a.min(),delta_max_pb=a.max())
    if simula:z.update(shuffle(anno[j],u,r))
    return z
def finestre(t,st,k,complete):
    for tag,mask in [('82',t>=0),('36',(t>=24)&(t<60)),('23',(t>=24)&(t<47)),('ordinari',(t>=24)&(t<47)&~forte[t]),
        ('2022',(t>=24)&(t<36)),('2023',(t>=36)&(t<48)),('2024',(t>=48)&(t<60)),('fuori36',(t<24)|(t>=60))]:
        for stato,sz in [('tutte',t>=0),('calma',st[:,0]==1),('movimento',st[:,0]==0),('indice',st[:,6]==1),('coppia',st[:,7]==1),('stallo',st[:,1]==1)]:
            if tag not in ('82','36') and stato not in ('tutte','calma'):continue
            base=mask&complete&sz
            if not base.any():continue
            yield tag,stato,0,base
            if tag in ('82','36') and stato in ('tutte','calma'):yield tag,stato,1,non_overlap(k,base)
allrows=[];real=[];pan=[];freq=[];detail=[];sens=[]
for m in sys.argv[1:] or ['TR','USA','EU']:
    with np.load(f'sim8/{m}_mercato.npz') as data:mo=data['mo'];d=data['days']
    with np.load(f'sim3/{m}_nav.npz') as z:h=z['lungo_FULL_c1_H'][mo]
    forte=h[1:]/h[:-1]>=1.1
    for sc in ('c1','c2'):
        for g in G:
            with np.load(f'sim22/{m}_{g}_{sc}_fit.npz') as fi:
                z,st,rami,fees,pol,pr,y=(fi[l] for l in ('z','st','rami','fees','azioni','pred','y'))
            with np.load(f'sim22d/{m}_{g}_{sc}_fit.npz') as fi:
                pol=np.column_stack([pol,fi['azioni']]);yd=fi['y']
            k=z[:,1].astype(int);t=np.searchsorted(mo,k,'right')-1;anno=t//12
            complete=np.isfinite(y).all(1);maturi=complete&np.isfinite(pr[:,0])
            r=(rami[:,:,-1]-rami[:,0:1,-1])*1.e4/z[:,4:5]
            f=(fees[:,0:1]-fees)*1.e4/z[:,4:5]
            assert np.allclose(r[complete,1:],y[complete,:2]*1.e4)
            for tag,mask in [('82',t>=0),('36',(t>=24)&(t<60))]:
                j=mask&complete
                sens.append(dict(area=m,gruppo=g,scenario=sc,periodo=tag,n=j.sum(),maturi=(j&maturi).sum(),
                    cambia_stallo=((abs(y[j,4:]-y[j,2:4])>1.e-10).any(1)).sum(),
                    cambia_distanza=((abs(yd[j,4:]-yd[j,2:4])>1.e-10).any(1)).sum(),
                    cambia_decisione=(pol[j,-1]!=pol[j,-2]).sum()))
            for tag,regime,dist,mask in finestre(t,st,k,complete):
                if g!='FULL' and (tag not in ('82','36') or regime not in ('tutte','calma') or dist):continue
                for j,name in enumerate(NUOVE+'D'):
                    if g!='FULL' and name not in 'PD':continue
                    sim=g=='FULL' and tag in ('82','36') and regime in ('tutte','calma')
                    rec=sintesi(mask,dict(area=m,scenario=sc,regola=name,periodo=tag,stato=regime,distanti=dist),
                            r,f,pol[:,j],sim)
                    if g=='FULL':allrows.append(rec)
                    else:pan.append(dict(**rec,gruppo=g))
            if g=='FULL':
                for i in np.flatnonzero(complete):
                    detail.append(dict(area=m,scenario=sc,mese=str(d[k[i]])[:7],calma=st[i,0],indice=st[i,6],coppia=st[i,7],stallo=st[i,1],maturo=maturi[i],
                        fermo_pb=r[i,1],meta_pb=r[i,2],**dict(zip(NUOVE+'D',pol[i]))))
    for src,names in [('sim22',NUOVE),('sim22d','D')]:
        with np.load(f'{src}/{m}_azioni.npz') as actions,np.load(f'{src}/{m}_rami.npz') as rr:
            for sc in S:
                for name in names:
                    key=f'lungo_FULL_{sc}_'+('P' if name=='D' else name)
                    a=actions[key]
                    k=a[:,1].astype(int);q=a[:,9];t=np.searchsorted(mo,k,'right')-1;anno=t//12
                    st=np.column_stack([a[:,10:16],a[:,22:]])
                    if name in 'PD':
                        paths=rr[key];fees=rr[key+'_spesa']
                        r=(paths[:,:,-1]-paths[:,0:1,-1])*1.e4/a[:,4:5]
                        f=(fees[:,0:1]-fees)*1.e4/a[:,4:5]
                        complete=np.isfinite(r).all(1)
                    for tag,regime,dist,mask in finestre(t,st,k,np.ones(len(k),bool)):
                        meta=dict(area=m,scenario=sc,regola=name,periodo=tag,stato=regime,distanti=dist)
                        if not dist:
                            u=q[mask]
                            freq.append(dict(**meta,n=len(u),fermo=(u==0).sum(),meta=(u==.5).sum(),tutto=(u==1).sum(),media_pct=100*u.mean(),
                                  con_stima=np.isfinite(a[mask,16]).sum()))
                        if name in 'PD':
                            cur=non_overlap(k,mask&complete) if dist else mask&complete
                            rec=sintesi(cur,meta,r,f,q,False)
                            if rec:real.append(rec)
    print(m,flush=True)
for nm,l in [('comuni',allrows),('conti',real),('frazioni',freq)]:
    for m in set(r['area'] for r in l):write([r for r in l if r['area']==m],nm+'_'+m)
write(detail,'episodi',True);write(sens,'sensibilita_etichette',True);write(pan,'cambi_panieri',True)
df=pd.DataFrame(sens);write(df[df.gruppo=='FULL'],'etichette')
a=pd.DataFrame(pan);write(a.groupby(['area','scenario','regola','periodo','stato']).agg(panieri=('gruppo','size'),vantaggio_mediano_pb=('delta_netto_pb','median'),positivi=('delta_netto_pb',lambda v:(v>1.e-7).sum()),frazione_mediana=('media_pct','median')).reset_index(),'decisioni_panieri')
