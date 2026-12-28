"""Riscontro dei file privati senza dipendenza dal programma che ha simulato W23."""
import os,sys,hashlib
from pathlib import Path
import numpy as np,pandas as pd
assert __debug__
sys.path.insert(0,str(Path('W10').resolve()))
import conto
w=Path('W23');p=w/'privato'
cat=pd.read_csv('W17/privato/universo.csv',keep_default_na=False)
b0=pd.read_csv('W21N/privato/barriere.csv').set_index(['gruppo','area','modello'])
ref=pd.read_csv(p/'conti.csv',float_precision='round_trip').set_index(['gruppo','area','metodo','scenario'])
glist=['FULL']+[f'{j:02}{a}' for j in range(1,16) for a in 'AB']
M=['TR','USA','EU']
for j in range(1,16):
    x=cat[f'{j:02}A']
    assert (x^cat[f'{j:02}B']).all() and cat.groupby('gruppo17')[x.name].nunique().max()==1
fits=pd.read_csv(p/'fit.csv')
assert not fits.duplicated(['gruppo','mese','fonte']).any()
for j in range(1,16):
    t=fits[(fits.fonte=='I')&fits.gruppo.str.startswith(f'{j:02}')].groupby('mese').n.sum()
    base=fits[(fits.fonte=='I')&(fits.gruppo=='FULL')].set_index('mese').n
    assert len(t)==58 and (t==base).all()
def stop_check(f,st,en,orig,dist,expected):
    # Quantità prima dello stop = quantità in chiusura meno eseguiti di stop.
    t=f['day'].astype(int)-st
    u,inv=np.unique(f['id'],return_inverse=True)
    daily=np.zeros((en-st,len(u)))
    filled=np.zeros_like(daily)
    np.add.at(daily,(t,inv),f['qty'])
    np.add.at(filled,(t,inv),f['qty']*f['stop'])
    h=daily.cumsum(axis=0)-filled
    i,j=np.where(h>0);k=i+st;r=u[j]
    valid=obs[k,r]
    k,r,i,j=k[valid],r[valid],i[valid],j[valid]
    def hit(val):
        cut=pc[k,r]*(1-val[k,r])
        return (op[k,r]<=cut)|((lo[k,r]>0)&(lo[k,r]<=cut))
    past=hit(orig);alt=hit(dist)
    np.testing.assert_array_equal(past,filled[i,j]<0)
    changed=abs(orig[k,r]-dist[k,r])>1.e-12
    got=[len(r),changed.sum(),past.sum(),(past&~alt).sum(),(~past&alt).sum(),(past&alt&changed).sum()]
    np.testing.assert_array_equal(got,expected.values)
def sd(v):
    r=np.diff(v)/v[:-1]
    return np.sqrt(np.dot(r-r.mean(),r-r.mean())/(len(r)-1))
cnt=0;ordcnt=0;test=0;ns=0;maxerr=0;cols=[];bridge=[];basecnt=0
methods=['D','XD101','R010','R','D_I','XD101_I','D_EXT','X_EXT','X_SCALA_OLD','D_A','XD101_A']
for m in M:
    op,lo,pc,obs,_,_,_=conto.griglia(m,m=='TR')
    orig=conto.carica(m)['dist']
    part=cat[cat.market==m]
    for g in glist:
        allowed=part[g].values if g!='FULL' else np.ones(len(part),bool)
        with np.load(p/f'{g}_{m}.npz') as ar:
            d=pd.DatetimeIndex(ar['dates']);mo=np.flatnonzero(~d.to_period('M').duplicated())
            st=int(ar['start']);init=int(ar['init']);end=len(d)-1
            assert len(mo)==83 and st==mo[48] and end==mo[82]
            np.testing.assert_array_equal(ar['cuts'],mo[47:81])
            rv=ar['rv']
            for v in ['O','I','A']:
                f=ar['fv_'+v];s=ar['scala_'+v]
                for a,b,i,h in zip(mo[35:69],mo[47:81],mo[48:82],mo[49:83]):
                    r=slice(a-init,b-init+1)
                    val=min(1.,sd(rv[r])/sd(f[r]))
                    err=np.max(abs(s[i:h]-val));maxerr=max(err,maxerr)
                    assert i-b>=18 and err<1e-12
                    ns+=1
                if v=='O':continue
                with np.load(p/f'distanze/{g}_{v}.npz') as ft:
                    dist=ft[m]
                    assert (dist[:,:-2][:,~allowed]==.055).all()
                    if v=='I':
                        for lab in ['D','XD101']:
                            stop_check(ar[lab+'_ord'],st,end,orig,dist,b0.loc[g,m,lab])
                            test+=1
                assert allowed[ar['ff_'+v]['id']].all()
                iw=ar['D_'+v+'_w']
                cntactive=(iw>0).sum(1)
                np.testing.assert_allclose(ar['XD101_'+v+'_w'].sum(1),cntactive*.5*s[st:end],atol=1.e-12,rtol=0)
            for lab in methods:
                for sc in ['base','ritardo','severo']:
                    key=lab+('' if sc=='base' else '_'+sc)
                    nav=ar[key];f=ar[key+'_ord'];r=ref.loc[g,m,lab,sc]
                    assert allowed[f['id']].all() and min(f['day'])>=st and max(f['day'])<end
                    assert len(f)==r.ordini and f['stop'].sum()==r.stop
                    ann=np.expm1(np.log(nav[-1]/nav[0])*365.2425/(d[end]-d[st]).days)*100
                    np.testing.assert_allclose([nav[0],nav[-1],ann,(nav/np.maximum.accumulate(nav)-1).min()*100],[10000,r.saldo,r.CAGR,r.maxDD],rtol=0,atol=1e-8)
                    cnt+=1;ordcnt+=len(f)
                    if lab in ['D','XD101','R','R010']:basecnt+=1
                    for k,l,label in [(48,82,'34mesi'),(48,72,'24mesi'),(48,60,'2024'),(60,72,'2025'),(72,82,'2026_10m')]:
                        a,b=mo[k],mo[l]
                        gain=nav[b-st]/nav[a-st]
                        perf=gain**(365.2425/(d[b]-d[a]).days)-1 if 'mesi' in label else gain-1
                        cols.append([m,g,sc,lab,label,100*perf])
            for seq in [('D','D_EXT','D_I'),('XD101','X_EXT','X_SCALA_OLD','XD101_I')]:
                x=np.array([ref.loc[g,m,lab,'base'].CAGR for lab in seq])
                delta=np.diff(x)
                assert abs(delta.sum()-(x[-1]-x[0]))<1e-11
                bridge.append([g,m,seq[0],*delta[:2],delta[2] if len(delta)>2 else 0.,x[-1]-x[0]])
assert test==186 and cnt==3069 and basecnt==1116 and ns==9486
print('Verifica sullo storico. Confronti W21-N su posizioni fisse coincidenti',test)
print('Maschere complementari, nessun titolo estraneo negli ordini. Conti',cnt,'ordini',ordcnt,'controlli W21',basecnt)
print('Controlli mensili del coefficiente XD101',ns,'errore massimo',maxerr)
print('Prefissi interni',3162*3,'prefissi esterni',3162*4,'inclusi saldi finali')
a=pd.DataFrame(bridge,columns='gruppo area modello stop_esterno S11 scala totale'.split())
a.to_csv(p/'passaggi.csv',index=False,float_format='%.13g')
result=pd.DataFrame(cols,columns='area gruppo scenario modello periodo valore'.split())
z=[]
for (m,sc,label),b in result.groupby(['area','scenario','periodo']):
    pivot=b.pivot(index='gruppo',columns='modello',values='valore')
    for s,t in [(s,t) for s in ['D_I','XD101_I','D_A','XD101_A'] for t in ['R010','R']]+[('XD101_I','D_I')]:
        dif=pivot[s]-pivot[t];x=dif.drop('FULL')
        z.append([m,sc,label,s,t,x.median(),x.quantile(.1),sum(x>1e-8),sum(abs(x)<=1e-8),sum(x< -1e-8),dif['FULL']])
pd.DataFrame(z,columns='area scenario periodo modello confronto mediana p10 meglio pari peggio catalogo'.split()).to_csv(w/'incrocio.csv',index=False,float_format='%.12g')
