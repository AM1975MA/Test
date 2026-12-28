"""Audit dei segnali storici di Perseo W24. Avviare dalla stessa radice di W21."""
import sys, ast, inspect, warnings, hashlib
from pathlib import Path
from types import SimpleNamespace as NS
from zipfile import ZipFile
import pandas as pd
import numpy as np
assert __debug__
sys.dont_write_bytecode=True
root=Path.cwd()
dest=Path(__file__).resolve().parent
sys.path.insert(0,str(root/'W19'))
import piani as w  # imposta la directory corrente a D2
R=w.sel.F
P=R/'project'
M=w.M
END=pd.Timestamp('2026-11-02')
BM=dict(USA='SPY',EU='EXSA.DE',TR='IE00B5BMR087')
def functions(path,names,env):
    # Nessun avvio dei programmi storici. Importiamo solo le funzioni indicate.
    tree=ast.parse(path.read_text())
    tree.body=[a for a in tree.body if isinstance(a,ast.FunctionDef) and a.name in names]
    assert set(a.name for a in tree.body)==set(names)
    for f in tree.body:
        f.body=[a for a in f.body if not (isinstance(a,ast.ImportFrom) and a.module=='prova')]
    exec(compile(tree,str(path),'exec'),env)

def frozen():
    env=dict(np=np,pd=pd,sys=sys,warnings=warnings,CACHE=R/'corrette',M=M,R=R,P=P,PROJECT=P,
             END=END,COST=.0017,KEY=['market','date','kind'],ARMS=['U109','CAL_MEAN_DD0'],
             metadata=w.sel.metadata)
    functions(P/'u91/applica.py',['weight_signal'],env)
    functions(P/'u108/selezione.py',['rotations'],env)
    functions(P/'u93/market.py',['reserve_confirm'],env)
    env['market']=NS(BM=BM,reserve_confirm=env['reserve_confirm'])
    functions(R/'f7/native.py',['reconstruct'],env)
    functions(R/'f7/synthesis.py',['proposals','fit','calibrate','choose','cluster_rosters','native_variants'],env)
    q=pd.read_csv(R/'m6/results/pair_forecasts.csv.gz',parse_dates=['date','known','end'])
    assert (q.known<q.date).all() and (q.end.dropna()>q.loc[q.end.notna(),'date']).all()
    proposals=env['proposals'](q)
    z=env['calibrate'](proposals)
    plans,audit=env['choose'](z)
    h=z[z.kind=='DD0']
    # Riesame indipendente dell'intercetta e del tasso di successo, senza accedere a esiti immaturi.
    for row in h.itertuples():
        cut=row.date.to_period('M').start_time
        eligible=h.loc[(h.end<cut)&(h.date<cut)&h.net.notna()]
        local=eligible[eligible.market==row.market]
        assert row.calibrated==(len(local)>=8 and eligible.date.dt.to_period('M').nunique()>=12)
        if not row.calibrated: continue
        def means(v):
            return ((v.net-v.pred).mean(),(1+(v.net>0).sum())/(2+len(v)))
        d,p=np.mean([means(eligible),means(local)],0)
        assert abs(row.mean-row.pred-d)<1e-12 and abs(row.prob-p)<1e-12
        assert row.last_maturity==eligible.end.max()<cut
    return env,plans,audit,h

def ranks(m,b,local):
    raw=pd.concat([pd.read_csv(x) for x in sorted((P/'u76/results'/m).glob('CANDIDATI_*.csv.gz'))])
    assert (raw.known<raw.date).all() and (raw.score_date<raw.date).all()
    raw['stamp']=raw.known
    if m=='EU':
        cal=pd.read_csv(R.parent/'results/calendar_eu.csv.gz')
        summary=pd.read_csv(R.parent/'results/calendar_summary.csv',usecols=['date','score_date'])
        cal=cal.merge(summary,on='date',validate='m:1',how='left')
        cal['stamp']=cal.last_local_session
        raw=pd.concat([cal,raw[~raw.date.isin(cal.date)]],ignore_index=True)
    bymonth={mo:g.copy() for mo,g in raw.groupby(raw.date.str[:7])}
    months=[]
    for mo,grp in bymonth.items():
        events=[e for e in b.events if e.row.date[:7]==mo]
        if not events or mo<'2022-01':continue
        dates=[e.row.date for e in events]
        assert grp.date.nunique()==1 and not grp.ticker.duplicated().any()
        ok=grp[grp.eligible & grp['rank'].notna() & grp.ticker.isin(b.names)]
        key=ok.sort_values(['rank','ticker']).ticker
        for e in events:np.testing.assert_array_equal(e.ra,b.names.get_indexer(key))
        assert not ok[['score_date','stamp']].isna().any().any()
        assert (ok.score_date<min(dates)).all() and (ok.stamp<min(dates)).all()
        assert (ok.date<=min(dates)).all() and ok.score_date.nunique()==1
        # Ricostruzione dell'ordine da U40 a parità di ammissibilità, prima del filtro sui nomi.
        score_day=ok.score_date.iloc[0]
        sc=local[(local.market==m)&(local.signal_date==score_day)]
        hits=errs=0
        if not sc.empty:
            score=grp.ticker.map(sc.set_index('ticker').score).where(grp.eligible)
            rec=score.rank(method='max',ascending=False)
            hits=int((grp['rank'].notna() & grp.eligible & grp.ticker.isin(b.names) & score.notna()).sum())
            errs=int((~np.isclose(rec,grp['rank'],equal_nan=True)&grp.eligible&grp.ticker.isin(b.names)).sum())
        months.append(dict(area=m,periodo=period(mo),mesi=1,decisioni=len(events),righe=len(ok),
                           righe_calendario_locale=int(ok.known.isna().sum()),righe_senza_data=0,
                           anticipo_min_gg=(pd.Timestamp(min(dates))-pd.Timestamp(max(ok.stamp.max(),score_day))).days,
                           mesi_u40=int(len(sc)>0),ranghi_u40=hits,differenze_u40=errs))
    return months
def period(day):
    return '2022-23' if day<'2024-01' else '2024-26'
def plans_for_area(m,b,env,proposals,audit,h):
    u,op,cl=env['reconstruct'](m)
    replay,checks=env['native_variants'](m,{'CAL_MEAN_DD0':proposals[m]['CAL_MEAN_DD0']},u,op,cl)
    f7=replay['CAL_MEAN_DD0']
    keep=['a','b','known','quota_a_se_coppia','quota_b_se_coppia']
    for typ,calc in [('U109',u),('F7',f7)]:
        orig=pd.read_csv(R/'plans'/f'{m}_{typ}.csv',parse_dates=['date','known']).set_index('date')
        pd.testing.assert_frame_equal(calc[keep],orig[keep],check_names=False,check_dtype=False,atol=1.e-12,rtol=0.)
    dates=b.ds[b.ix]
    source=pd.read_csv('et12/dati/piani.csv',parse_dates=['date','known','prior']).query('market==@m and date<@END').set_index('date')
    assert dates.equals(source.index)
    assert (source.known<source.index).all() and (source.prior.dropna()<source.prior.dropna().index).all()
    for col,d in [(['origin_a','origin_b','known'],u),(['a','b','known'],f7)]:
        pd.testing.assert_frame_equal(source[col].set_axis(['a','b','known'],axis=1),d.loc[dates,['a','b','known']],check_names=False,check_dtype=False)
    tag='INTRAMESE' if m=='TR' else 'SOSTITUTO'
    swaps=pd.read_csv(P/'u109/risultati'/f'scambi_{m}.csv.gz',parse_dates=['known','date']).query('method==@tag and executed').set_index('date')
    assert (swaps.known<swaps.index).all()
    pd.testing.assert_frame_equal(u.loc[swaps.index,['a','b','known']],swaps[['a','b','known']],check_dtype=False)
    rows=[]
    for start,end in [('2022-01-01','2024-01-01'),('2024-01-01','2026-11-02')]:
        idx=source.index[(source.index>=start)&(source.index<end)]
        aa=audit[(audit.market==m)&audit.date.isin(idx)]
        dd=h[(h.market==m)&h.date.isin(idx)]
        assert len(aa)==len(idx)
        mod=(u.loc[idx,['a','b']]!=f7.loc[idx,['a','b']]).any(axis=1)
        np.testing.assert_array_equal(mod.to_numpy(),source.loc[idx,'changed'].to_numpy())
        rows.append(dict(area=m,periodo=period(start),piani=len(idx),scambi_U109=swaps.index.isin(idx).sum(),
                         prior_mancante=source.loc[idx,'prior'].isna().sum(),proposte_DD0=len(dd),calibrate=dd.calibrated.sum(),
                         superano_soglie=aa.accepted.sum(),cambi_F7=mod.sum(),discrepanze_piani=0))
    return rows
def local_scores():
    with ZipFile(next((R.parent/'evidence').glob('PERSEO_U40*.zip'))) as arc:
        return pd.read_csv(arc.open('PERSEO_U40/inputs/LOCAL_SCORES.csv.gz'),compression='gzip')

def export(rows,keys,name):
    tab=pd.DataFrame(rows)
    agg={k:'min' if k.startswith('anticipo') else 'sum' for k in tab if k not in keys}
    x=tab.groupby(keys,as_index=False).agg(agg)
    x.to_csv(dest/name,index=False)
    print(x.to_string(index=False),flush=True)

def local_coverage(b):
    frame=w.fc[w.fc.market==b.m]
    src={}
    for dt,g in frame.groupby('date'):
        h=b.d.get_loc(dt)
        r=np.isfinite(b.lr[h-63:h])
        pos=g.set_index('ticker').loc[b.names].position.to_numpy()>0
        src[dt[:7]]=(r,pos)
    return src

def recheck(b,gr,src,without):
    m=b.m
    k=w.U[f'{gr}_{m}_B']
    if gr!='FULL':
        other=w.U[f'{gr[:-1]}{"A" if gr.endswith("B") else "B"}_{m}_B']
        np.testing.assert_array_equal(k,~other)
    local=[]
    diagnostics=[]
    for e in b.events:
        if e.row.date<'2022-01-01':continue
        mo=e.row.date[:7]
        z=NS(**vars(e))
        dif=days=0
        if mo in src:
            r,pos=src[mo]
            def mask(allowed):
                good=r[:,pos&allowed].sum(1)>=10
                ok=r&good[:,None]
                return good,(ok.sum(0)>=42)&(ok[-21:].sum(0)>=14)
            orig,av=mask(np.ones_like(k));good,avail=mask(k)
            np.testing.assert_array_equal(e.av,av)
            days=int((orig!=good).sum())
            dif=int(((avail!=av)&k).sum())
            z.av=z.fresh=avail
            z.order=e.order[avail[e.order]]
        usable=np.unique(b.fam[z.order[k[z.order]]]).size>=2
        if usable:local.append(z)
        diagnostics.append((e,days,dif,usable))
    # Diagnosi della sola formazione, senza esecuzione.
    active=[v[0] for v in diagnostics]
    copy=lambda events:NS(**(vars(b)|{'events':events}))
    no=without(copy(active),k)
    loc=w.histplan(copy(local),k)
    rec=w.histplan(b,k)
    out=[]
    with np.load(w.W/'piani'/gr/(m+'_B.npz')) as base:
        for typ in ['D','NO_CLUSTER']:
            original=base[typ][0]
            np.testing.assert_allclose(rec[typ][0][0],original,rtol=0,atol=1.e-12,equal_nan=True)
            np.testing.assert_array_equal(rec[typ][1],base[typ+'_mode'])
            for e,days,dif,usable in diagnostics:
                old=original[e.e]
                diag=no[typ][0][0,e.e]
                limited=loc[typ][0][0,e.e]
                ix=old[:2].astype(int)
                assert k[ix].all() and k[diag[:2].astype(int)].all()
                if usable:assert k[limited[:2].astype(int)].all()
                # Invertire gli slot non equivale a cambiare coppia.
                change=lambda new:set(ix)!=set(new[:2])
                def same_names_diff_weight(new):
                    if change(new):return False
                    val=new[3] if old[0]==new[0] else 1.-new[3]
                    return abs(old[3]-val)>1e-10 or old[4]!=new[4]
                ext=int((~k[e.init[:2]]).sum())
                app=bool(old[6])
                assert not app or (old[5] and e.row.changed and k[e.init].all())
                out.append(dict(area=m,periodo=period(e.row.date),campione='intero' if gr=='FULL' else 'meta',
                             piano=typ,eventi=1,orig_esterne=ext>=1,entrambe_esterne=ext==2,
                             orig_uguale=bool(old[5]),proposte_F7=e.row.changed,F7_eseguite_nel_piano=app,
                             F7_fuori_meta=bool(e.row.changed and not k[e.init].all()),
                             filtro_giorni_diverso=days>0,filtro_titoli_diverso=dif>0,astensione_locale=not usable,
                             filtro_coppia=usable and change(limited),filtro_peso=usable and same_names_diff_weight(limited),
                             solo_ranghi_coppia=change(diag),solo_ranghi_peso=same_names_diff_weight(diag)))
    return out

def half_tests(b):
    src=local_coverage(b)
    # Si tolgono simultaneamente le due priorità U109 e il possibile scambio F7.
    s=inspect.getsource(w.histplan)
    assert s.count('chosen=q.copy()')==1 and s.count('and row.changed and')==1
    patch=s.replace('chosen=q.copy()','chosen=[-1,-1]').replace('and row.changed and','and False and')
    env=dict(vars(w));exec(patch,env)
    rows=[]
    for gr in w.groups:
        rows.extend(recheck(b,gr,src,env['histplan']))
    return rows

if __name__=='__main__':
    env,prop,audit,h=frozen()
    w.fc=w.sel.load_fc()
    local=local_scores()
    plan=[];rank=[];halves=[]
    w.H={}
    for m in M:
        b=w.hist(m);w.H[m]=b
        rank.extend(ranks(m,b,local))
        plan.extend(plans_for_area(m,b,env,prop,audit,h))
        halves.extend(half_tests(b))
        del w.H[m];w.pair.cache_clear();w.fav.cache_clear()
        print(m,'ok',flush=True)
    export(plan,['area','periodo'],'origini.csv')
    export(rank,['area','periodo'],'ranghi.csv')
    export(halves,['area','periodo','campione','piano'],'meta.csv')
