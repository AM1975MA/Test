"""Verifica indipendente ET204, da eseguire dalla radice dopo la costruzione dei piani."""
from pathlib import Path
import numpy as np
import pandas as pd

O=Path('et204/out')
def matrici(m,d,tit,p):
    # Ricostruzione dell'accordo di ET202B dalle graduatorie di origine.
    root=Path('inputs/Perseo_F29')
    f=pd.concat(pd.read_csv(x) for x in sorted((root/'frozen/project/u76/results'/m).glob('CANDIDATI_*.csv.gz')))
    assert (f.known<f.date).all() and (f.score_date<f.date).all()
    if m=='EU':
        e=pd.read_csv(root/'results/calendar_eu.csv.gz')
        assert (e.last_local_session<e.date).all()
        f=pd.concat([e,f[~f.date.isin(e.date)]])
    f=f.loc[f.eligible&f['rank'].notna()&f.ticker.isin(tit)]
    bydate=dict(tuple(f.groupby('date')))
    origini=np.flatnonzero(~d.to_period('M').duplicated())
    assert sorted(bydate)==list(d[origini].strftime('%Y-%m-%d'))
    op=p['O']; ok=p['observed']
    y=np.full((len(origini),len(tit)),np.nan)
    for i,k in enumerate(origini):
        if k+20>=len(d):break
        g=bydate[str(d[k].date())].sort_values(['rank','ticker'])
        assert g.ticker.is_unique
        j=tit.get_indexer(g.ticker)
        keep=ok[k,j]&ok[k+20,j]
        w=j[keep]
        moves=pd.Series(op[k+20,w]/op[k,w]-1)
        assert np.isfinite(moves).all()
        q=(len(j)-1-2*np.arange(len(j)))/len(j)
        y[i,w]=q[keep]*(2*moves.rank().to_numpy()-1-len(w))/len(w)
    return origini,y

def verifica_stati(m,d,tit,p,b,c):
    # Ricalcolo delle letture. Ogni prefisso termina il giorno prima della lettura.
    ks=np.flatnonzero((~d.to_period('W').duplicated())&(d.year>=2024)&(d<d[-1]))
    np.testing.assert_array_equal(ks,b['ks'])
    orig,y=matrici(m,d,tit,p)
    cop=np.isfinite(c).sum(1)
    anomalie=cop<.5*pd.Series(cop).rolling(20).median().shift().to_numpy()
    np.testing.assert_array_equal(anomalie[ks-1],b['sospesa'])
    score=b['score']; q=b['Q']; cnt=b['n']; delta=0.
    for j,k in enumerate(ks):
        fine=np.searchsorted(orig+20,k)
        assert fine==b['mesi_maturi'][j] and orig[fine-1]+20==b['ultimo_esito'][j]<k
        yt=y[:fine]
        fatt=0.5**((d[k].to_period('M').ordinal-d[orig[:fine]].to_period('M').asi8)/12.)
        ok=np.isfinite(yt)
        atteso=np.nansum(yt*fatt[:,None],0)/(12+(ok*fatt[:,None]).sum(0))
        np.testing.assert_array_equal(cnt[j],ok.sum(0))
        np.testing.assert_allclose(score[j],atteso,atol=2e-15,rtol=0)
        delta=max(delta,float(np.max(abs(score[j]-atteso))))
        ix=np.flatnonzero(~anomalie[:k])[-64:]
        np.testing.assert_array_equal(ix,b['riferimenti'][j])
        if anomalie[k-1]:
            assert j and np.array_equal(q[j],q[j-1])
        else:
            t=c[ix]; v=np.diff(np.log(t),axis=0)
            good=np.isfinite(t[[-1,-6,-22,-64]]).all(0)&(np.isfinite(t).sum(0)>=60)&(np.isfinite(v).sum(0)>=55)
            good[good]=np.nanstd(v[:,good],0,ddof=1)>0
            np.testing.assert_array_equal(good,q[j])
    return ks[~b['sospesa']],delta

def ricostruisci(m):
    p=np.load(f'tmp/prices_{m}.npz'); b=np.load(f'tmp202b/lista_{m}.npz')
    d=pd.DatetimeIndex(p['dates']); t=pd.Index(p['tickers'][:-2]); cl=p['close'][-len(d):]
    assert d.is_unique and d.is_monotonic_increasing and t.is_unique
    np.testing.assert_array_equal(p['calendar'][-len(d):],d)
    np.testing.assert_array_equal(d,b['dates']); np.testing.assert_array_equal(t,b['tickers'])
    c=np.where(p['low_observed'][:,:-2]&(cl>0),cl,np.nan)
    lett,errore=verifica_stati(m,d,t,p,b,c)
    prima=np.load(f'tmp203/piani_{m}.npz'); dopo=np.load(f'tmp204/piani_{m}.npz')
    sel=np.r_[0:91,182:273,182:273,182:273]
    for key in ('ix','mesi'):np.testing.assert_array_equal(dopo[key],prima[key])
    for key in ('r','ids','mode','alert'):np.testing.assert_array_equal(dopo[key],prima[key][sel])
    ix=prima['ix']; ix=ix[ix>=prima['mesi'][24]]
    assert len(ix)==(43 if m=='TR' else 34) and np.all(np.diff(ix)>0)
    np.testing.assert_array_equal(ix,np.flatnonzero(p['events'][:-1]&(np.arange(len(d)-1)>=prima['mesi'][24])))
    target=dopo['w']; base=prima['w'][sel]; first=ix[0]
    np.testing.assert_array_equal(target[:182],base[:182])
    np.testing.assert_array_equal(target[182:,:4],base[182:,:4])
    np.testing.assert_array_equal(target[182:,4,:first],base[182:,4,:first])
    w0=base[91:182,4]
    w=target[182:,4].reshape(2,91,len(d),2)
    assert np.isfinite(w).all() and (w>=0).all() and (w.sum(-1)<=w0.sum(-1)+1.e-12).all()
    np.testing.assert_array_equal(w>0,np.stack([w0>0]*2))
    names=prima['ids'][182:273,4]
    q=b['Q']; cnt=b['n']; scores=b['score']; allks=b['ks']
    adj=p['C']; price=np.where(p['observed']&np.isfinite(adj)&(adj>0),adj,np.nan)
    # I prezzi mancanti non producono rendimenti zero. Nessun riempimento.
    logp=np.log(price)
    rows=[]
    for start,stop in zip(ix,np.r_[ix[1:],len(d)]):
        read=lett[lett<=start][-1]
        z=allks.searchsorted(read)
        assert not b['sospesa'][z] and b['ultimo_esito'][z]<read<=start
        good=q[z]&(cnt[z]>=12)&np.isfinite(scores[z])
        # Posizione centrale di ogni gruppo di punteggi identici nella distribuzione ordinata.
        ordered=np.sort(scores[z,good])
        lo=ordered.searchsorted(scores[z,good],'left')
        hi=ordered.searchsorted(scores[z,good],'right')
        tilt=np.ones(len(t)+2)
        tilt[np.flatnonzero(good)]=.8+.2*(lo+hi)/len(ordered)
        assert np.all((tilt>=.8)&(tilt<=1.2))
        series=np.diff(logp[start-64:start],axis=0)
        assert series.shape[0]==63
        assert np.all(names[:,start:start+1]==names[:,start:stop])
        counts=[]; resid=np.zeros(2); observations=0; neutral=0; changes=np.zeros(2,dtype=int)
        for j in range(91):
            codes=names[j,start]
            values,back=np.unique(w0[j,start:stop],axis=0,return_inverse=True)
            estimate=np.zeros((2,len(values),2))
            for u,raw in enumerate(values):
                live=raw>0
                if not live.any():continue
                indices=codes[live]
                assert np.all(indices<len(t))
                neutral+=(~good[indices]).sum()
                observations+=len(indices)
                x=series[:,indices]
                x=x[np.isfinite(x).all(1)]
                counts.append(len(x))
                f=raw*tilt[codes]; f*=raw.sum()/f.sum()
                for v,mix in enumerate((raw,f)):
                    scale=.5
                    if len(x)>=45:
                        # Volatilità dal prodotto scalare giornaliero, prima del limite.
                        rets=x@mix[live]
                        sigma=np.std(rets,ddof=1)*np.sqrt(252)
                        scale=.2/sigma if sigma>.2 else 1.
                    estimate[v,u]=mix*scale
            expected=estimate[:,back.reshape(-1)]
            actual=w[:,j,start:stop]
            resid=np.maximum(resid,np.abs(expected-actual).max(axis=(1,2)))
            np.testing.assert_allclose(actual,expected,rtol=0,atol=2.e-12,err_msg=f'{m} k={start} j={j}')
            changes+=(np.abs(expected-w0[j,start:stop]).max(axis=2)>1e-12).sum(axis=1)
        rows.append(dict(area=m,data=d[start].date(),ultima_chiusura=d[start-1].date(),lettura=d[read].date(),
            ultimo_esito=d[b['ultimo_esito'][z]].date(),N_qualificati=good.sum(),errore_score=errore,
            vettori_attivi=len(counts),gambe_attive=observations,neutre_non_idonee=neutral,
            minimo_rendimenti=min(counts,default=None),sotto45=sum(k<45 for k in counts),
            righe_per_variante=91*(stop-start),modificate_V=changes[0],modificate_F=changes[1],
            errore_V=resid[0],errore_F=resid[1]))
    return rows

if __name__=='__main__':
    a=pd.DataFrame([x for m in ['TR','EU','USA'] for x in ricostruisci(m)])
    a.to_csv(O/'audit_pesi.csv',index=False,float_format='%.12g')
    print(a.groupby('area').agg(dict(data='count',N_qualificati='min',errore_score='max',vettori_attivi='sum',
          gambe_attive='sum',neutre_non_idonee='sum',minimo_rendimenti='min',sotto45='sum',righe_per_variante='sum',
          modificate_V='sum',modificate_F='sum',errore_V='max',errore_F='max')).to_string())
