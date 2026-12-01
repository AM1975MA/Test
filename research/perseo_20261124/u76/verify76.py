"""Reconcile the data sources of every buy and compare genuinely truncated replays."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from quotes import HERE, PROJECT


def load_candidates(path):
    files=sorted(path.glob('CANDIDATI_[0-9][0-9][0-9][0-9].csv.gz'))
    return (pd.concat([pd.read_csv(f) for f in files],ignore_index=True) if files else
            pd.read_csv(path/'CANDIDATI.csv.gz'))


def verify_buys(path,bps,candidates):
    orders=pd.read_csv(path/'ORDINI.csv.gz').query("method=='U76' and bps==@bps and notional>0")
    plans=pd.read_csv(path/f'PIANI_{bps}.csv').set_index('date')
    reserve=pd.read_csv(path/f'CANDIDATI_RISERVA_{bps}.csv.gz')
    veto=pd.read_csv(path/f'VETO_{bps}.csv')
    grouped={d:g.set_index('ticker') for d,g in candidates.groupby('date')}
    details=[]
    for buy in orders.itertuples():
        d=buy.decision; row=plans.loc[d]; people=grouped[d]; ticker=buy.ticker
        assert buy.score_date==row.score_date<d<=buy.date and row.known<d
        assert people.at[ticker,'eligible']
        record=dict(date=buy.date,decision=d,latest_local_close=row.known,
                    local_score_date=row.score_date,us_score_date=row.us_score_date,
                    ticker=ticker,reason=buy.reason,local_rank=people.at[ticker,'rank'],
                    local_score=people.at[ticker,'score'],notional=buy.notional,cost=buy.cost)
        if buy.reason=='local_score':
            assert any(row[slot]==ticker and row[why]=='local_score' for slot,why in [('first','reason_a'),('second','reason_b')])
            assert people.at[ticker,'rank']<=2
            record['ranked_candidates']=people.score.where(people.eligible).count()
        elif buy.reason=='proxy':
            i=next(i for i,(slot,why) in enumerate([('first','reason_a'),('second','reason_b')]) if row[slot]==ticker and row[why]=='proxy')
            col=f'err{i}'
            assert people.at[ticker,col]<=.75 and people.at[ticker,f'proxycorr{i}']>=.75
            assert np.isclose(people.at[ticker,col],people[col].min(),atol=2e-10)
            assert row.us_score_date<d
            record.update(us_leader=(row.us_a,row.us_b)[i],tracking_error=people.at[ticker,col],
                          tracking_corr=people.at[ticker,f'proxycorr{i}'],tracking_weeks=people.at[ticker,f'weeks{i}'],
                          compared_proxies=people[col].count())
        elif buy.reason.startswith('veto_'):
            votes=veto[veto.date.eq(d)]
            choices=votes[votes.selected & votes.ticker.eq(ticker) & votes.action.eq(buy.reason[5:])]
            assert len(choices)==1
            pick=choices.iloc[0]
            eligible=votes[(votes.expected>.002)&(votes.harm<.35)&(~votes.action.eq('SWAP')|votes.weak.ge(.55))]
            assert len(eligible)>0 and np.isclose(pick.expected,eligible.expected.max(),atol=2e-10)
            record.update(expected_utility=pick.expected,harm_probability=pick.harm,
                          weak_probability=pick.weak,qualifying_actions=len(eligible))
        else:
            assert buy.reason in ('ranked_reserve','ranked_defense','ranked_fallback')
            eligible=(reserve[reserve.date.eq(d)].set_index('ticker')
                      if buy.reason=='ranked_reserve' else people)
            assert ticker==(row.reserve if buy.reason=='ranked_reserve' else row.defensive_candidate)
            cand=eligible.loc[ticker]
            assert cand.reserve_eligible and cand.trend>0 and cand.corr0<.8 and cand.n0>=50
            if 'corr1' in cand and pd.notna(cand.corr1):
                assert cand.corr1<.8 and cand.n1>=50
            assert np.isclose(cand.score,eligible.loc[eligible.reserve_eligible,'score'].max(),atol=2e-10)
            ranked=eligible.loc[eligible.reserve_eligible,'score'].sort_values(ascending=False)
            record.update(eligible_diversifiers=len(ranked),next_eligible_score=ranked.iloc[1] if len(ranked)>1 else np.nan,
                          trend=cand.trend,corr0=cand.corr0,n0=cand.n0,
                          corr1=cand.get('corr1',np.nan),n1=cand.get('n1',np.nan))
        details.append(record)
    return pd.DataFrame(details)


def rebuild_account(results,market,fee,cache):
    orders=pd.read_csv(results/'ORDINI.csv.gz',parse_dates=['date']).query("bps==@fee and method=='U76'")
    nav=pd.read_csv(results/'NAV.csv.gz',parse_dates=['date']).query("bps==@fee and method=='U76'").set_index('date').nav
    with np.load(cache/f'{market}_quotes.npz') as z:
        names=pd.Index(z['names']); dates=pd.DatetimeIndex(z['dates'])
        opens=pd.DataFrame(z['O'],index=dates,columns=names)
        mark=opens.fillna(pd.DataFrame(z['C'],index=dates,columns=names).ffill().shift()).fillna(1.)
    units=np.zeros(len(names));cash=10000.;worst=0.
    by_day={day:block for day,block in orders.groupby('date',sort=False)}
    for day,reported in nav.items():
        worst=max(worst,abs(cash+units@mark.loc[day].to_numpy()-reported))
        if day not in by_day:
            continue
        for r in by_day[day].itertuples():
            j=names.get_loc(r.ticker)
            if r.kind=='rebalance':
                assert np.isclose(r.price_adjusted,opens.at[day,r.ticker],rtol=2e-10)
            assert np.isclose(1+abs(r.notional)*fee/10000,r.cost,rtol=2e-10)
            units[j]+=r.notional/r.price_adjusted
            assert np.isclose(units[j],r.post_units,rtol=2e-9,atol=2e-7)
            cash-=r.notional+r.cost
    assert worst<.0001,(market,fee,worst)
    return worst


def check_prefix(full,short,cutoff):
    nav=pd.read_csv(full/'NAV.csv.gz');trunc=pd.read_csv(short/'NAV.csv.gz')
    pd.testing.assert_frame_equal(nav[nav.date<=cutoff].reset_index(drop=True),trunc,
                                  check_exact=False,atol=2e-6,rtol=1e-10)
    orders=pd.read_csv(full/'ORDINI.csv.gz');seen=pd.read_csv(short/'ORDINI.csv.gz')
    pd.testing.assert_frame_equal(orders[orders.date<cutoff].reset_index(drop=True),seen,
                                  check_exact=False,atol=2e-6,rtol=1e-10)
    for fee in (15,30):
        p=pd.read_csv(full/f'PIANI_{fee}.csv');q=pd.read_csv(short/f'PIANI_{fee}.csv')
        pd.testing.assert_frame_equal(p[p.date<cutoff].reset_index(drop=True),q[q.date<cutoff].reset_index(drop=True),
                                      check_exact=False,atol=1e-9,rtol=1e-10)
    return len(trunc),len(seen)


def main(root,prefix,cache):
    bounds=[];summary=[];evidence=[];buys=[]
    old=pd.read_csv(PROJECT/'u75/SINTESI.csv')
    tr_recent=pd.read_csv(PROJECT/'u75/TR_RISCONTRO.csv').set_index('method')
    for market in ('USA','EU','TR'):
        full=root/market;candidates=load_candidates(full)
        for fee in (15,30):
            details=verify_buys(full,fee,candidates)
            if fee==15:
                details.insert(0,'market',market)
                buys.append(details)
            evidence.append(dict(market=market,bps=fee,verified_buys=len(details),
                                 max_nav_error=rebuild_account(full,market,fee,cache)))
        if prefix is not None:
            for d in ('2023-06-15','2026-10-15'):
                count,ord_count=check_prefix(full,prefix/d/market,d)
                bounds.append(dict(market=market,cutoff=d,nav_rows=count,orders=ord_count,result='PASS'))
        new=pd.read_csv(full/'SINTESI.csv')
        for r in new.query("method=='U76'").itertuples():
            scenario='BASE' if r.bps==15 else 'DOPPIO'
            base=old[(old.market==market)&(old['case']==scenario)&(old.window==r.window)]
            row=dict(market=market,window=r.window,bps=r.bps,start=r.start,end=r.end,
                     cagr_u76=r.cagr,total_u76=r.total,maxdd_u76=r.maxdd)
            for tag,code in [('u44','U44'),('u75','CONFERMA')]:
                ref=base.loc[base.method==code].iloc[0]
                if r.bps==15 and r.window=='RECENTE' and market=='TR':
                    ref=tr_recent.loc[code]
                row.update({f'{f}_{tag}':ref[f] for f in ['cagr','total','maxdd']})
            summary.append(row)
    pd.DataFrame(summary).to_csv(root/'CONFRONTO.csv',index=False,float_format='%.12g')
    pd.DataFrame(evidence).to_csv(root/'VERIFICA_ACQUISTI.csv',index=False)
    pd.concat(buys,ignore_index=True).to_csv(root/'GIUSTIFICAZIONE_ACQUISTI.csv',index=False,float_format='%.12g')
    if bounds:
        pd.DataFrame(bounds).to_csv(root/'VERIFICA_TAGLI.csv',index=False)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--cache',type=Path,default=Path('work76'))
    p.add_argument('--prefix',type=Path)
    p.add_argument('--out',type=Path,default=HERE/'results')
    args=p.parse_args();main(args.out,args.prefix,args.cache)
