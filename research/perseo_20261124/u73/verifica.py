"""Verifica dei risultati dai prezzi e dei pesi rifacendo i fit su serie troncate."""
from dataclasses import replace
from pathlib import Path
import argparse
import numpy as np
import pandas as pd
from scipy.stats import rankdata,spearmanr
from studio import U72,OUT,PROJECT,MODELS,load_markets,features,build,train,training_examples,analog_weights
from fonti import Conferme


def outcomes(m,month,eligible,lag):
    to=month.reps[eligible];ret=m.execution[month.end+lag,to]/m.execution[month.entry+lag,to]-1
    ok=np.isfinite(ret);pct=np.full(len(m.families),np.nan);ordinal=pct.copy()
    pct[eligible[ok]]=(rankdata(ret[ok])-.5)/ok.sum()
    ordinal[eligible[ok]]=rankdata(-ret[ok],method='min')
    return pct,ordinal


def source_prefix(markets,cut):
    result={}
    for label,m in markets.items():
        end=m.dates.searchsorted(cut,side='right')
        result[label]=replace(m,dates=m.dates[:end],close=m.close[:end],execution=m.execution[:end],
                              months=[s for s in m.months if s.entry<end])
    return result


def repeat_prefix(label,markets,inputs,stamp,cut,stored,original,votes):
    pre=source_prefix(markets,cut);m=pre[label];cross=Conferme(pre,inputs,PROJECT)
    dates=list(original['dates']);book=markets[label]
    month=next(v for v in book.months if str(book.dates[v.entry].date())==stamp)
    assert m.dates[-1]==cut
    past=[v for v in m.months if str(m.dates[v.entry].date()) in dates and v.end<len(m.dates) and m.dates[v.end]<cut][-48:]
    hist=[]
    for h in past:
        s=m.dates[h.entry-1];day=str(m.dates[h.entry].date());r=original['FINALE100'][dates.index(day)]
        pool,_,x=features(m,h,h.entry-1);ext,_=cross.resolve(m,h,pool,s,day);d=build(m,h,r,pool,x,ext)
        y,absolute=outcomes(m,h,pool,0)
        hist.append(dict(end=m.dates[h.end],date=day,foreign_states={k:cross.source(k,s)[1] for k in pre if k!=label},
                         **training_examples(d,y,absolute<=2)))
    pool,state,_=features(m,month,month.entry-1)
    _,records=cross.resolve(m,month,pool,cut,stamp);reference=votes[votes.date==stamp].sort_values('family')
    new=pd.DataFrame(records).sort_values('family')
    assert list(new.family)==list(reference.family) and list(new.source_security)==list(reference.source_security)
    np.testing.assert_allclose(new[['rs21','rs63']],reference[['rs21','rs63']],atol=1.e-9)
    fit=train(hist);weights,previous=analog_weights(hist,state);fit.update(train(hist,weights))
    errs=[]
    for (model,target),(w,mu,sd,_) in fit.items():
        row=stored.loc[(str(cut.date()),model,target)]
        for actual,col in [(w,'coefficients'),(mu,'center'),(sd,'scale')]:
            err=np.max(abs(actual-np.fromstring(row[col],sep='|')))
            assert err<2.e-6,(label,stamp,model,target,err)
            errs.append(err)
    return dict(market=label,signal_decision=stamp,cutoff=str(cut.date()),mature=len(hist),fits=len(fit),
                max_abs_error=max(errs),foreign_sources_reconstructed=len(new),analogues=len(previous))


def main(inputs,tr,out):
    markets=load_markets(inputs,tr);qa=[];prefix=[]
    for label,m in markets.items():
        print(label,flush=True)
        ranked=np.load(out/f'RANK_{label}.npz');orig=np.load(U72/f'RANK_FINALE_{label}.npz')
        monthly=pd.read_csv(out/f'MESI_{label}.csv.gz').set_index(['date','lag','model'])
        fits=pd.read_csv(out/f'FIT_{label}.csv.gz').set_index('date')
        ballots=pd.read_csv(out/f'VOTI_{label}.csv.gz');coef=pd.read_csv(out/f'PESI_{label}.csv.gz').set_index(['cutoff','model','objective'])
        episodes=pd.read_csv(out/f'PRECEDENTI_{label}.csv.gz')
        assert (ballots.last_quote<=ballots['asof']).all() and (ballots['asof']<ballots.signal).all() and (ballots.security!=ballots.source_security).all()
        assert (ballots.source!=label).all() and not ballots.duplicated(['date','exposure']).any()
        assert (episodes.end<episodes.fit_cutoff).all() and (episodes.source!=label).all()
        trained=fits[fits.active]
        assert (trained.last_end<trained.cutoff).all() and trained.cutoff.nunique()==70
        assert fits.loc[fits.index>='2026-07','cutoff'].nunique()==1
        dates=list(orig['dates']);covered=0;rows=0
        for h in m.months:
            day=str(m.dates[h.entry].date())
            if day not in dates:
                continue
            t=dates.index(day);native=orig['FINALE100'][t]
            pool,_,_=features(m,h,h.entry-1);lookup=dict(zip(m.names[h.reps[pool]],pool,strict=True))
            for lag in (0,1):
                pct,ab=outcomes(m,h,pool,lag)
                for name in MODELS:
                    r=monthly.loc[(day,lag,name)]
                    ids=np.array([lookup[r.a],lookup[r.b]]);groups=h.groups[ids]
                    assert groups[0]!=groups[1] and np.min(groups)>=0 and len(set(m.families[ids]))==2
                    assert list(groups)==[r.cluster_a,r.cluster_b] and np.isfinite(pct[ids]).sum()==r.known
                    assert (pct[ids]>=.75).sum()==r.hit and (ab[ids]<=2).sum()==r.strict2
                    order=native if name=='U72' else ranked[name][t]
                    assert np.array_equal(order>0,native>0)
                    ok=(order>0)&np.isfinite(pct)
                    np.testing.assert_allclose(spearmanr(-order[ok],pct[ok]).statistic,r.ic,atol=1.e-8)
                    for f,g in zip(ids,groups,strict=True):
                        candidates=np.flatnonzero((native>0)&(h.groups==g))
                        seq=candidates[np.argsort(native[candidates])]
                        if name in ('U72','DIM','LOCALE','ESTERO'):
                            assert f==seq[0]
                        else:
                            assert f in seq[:2]
                    if name in ('ESTERO2','LOCALE2'):
                        stage=monthly.loc[(day,lag,name[:-1])]
                        assert [r.cluster_a,r.cluster_b]==[stage.cluster_a,stage.cluster_b]
                    rows+=1
                covered+=1
            if day[:7] in ('2022-04','2026-07'):
                prefix.append(repeat_prefix(label,markets,inputs,day,m.dates[h.entry-1],coef,orig,ballots))
        assert rows==82*2*len(MODELS)
        qa.append(dict(market=label,decisions=82,paired_lags=covered,pairs_checked=rows,unique_training_dates=trained.cutoff.nunique(),
                       votes_checked=len(ballots),past_windows_checked=len(episodes)))
    pd.DataFrame(qa).to_csv(out/'VERIFICA.csv',index=False)
    pd.DataFrame(prefix).to_csv(out/'PREFISSI.csv',index=False,float_format='%.10g')


if __name__=='__main__':
    cli=argparse.ArgumentParser();cli.add_argument('--inputs',type=Path,required=True);cli.add_argument('--tr-prezzi',type=Path,required=True)
    cli.add_argument('--out',type=Path,default=OUT);a=cli.parse_args();main(a.inputs,a.tr_prezzi,a.out)
