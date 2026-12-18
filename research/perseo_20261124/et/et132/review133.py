"""ET133. Replica con Hessiane esplicite delle due perdite e metodo di Newton."""
import argparse
import hashlib
import itertools
from pathlib import Path
import sys
import numpy as np
import pandas as pd
from scipy.special import expit, softmax

import review as v
sys.path.insert(0,'et131')
from freeze import design, data

B = Path('et132/b')
NEW = ['P','S','M','R']
RANK = np.arange(1,21)
OFF = -.25*np.log(RANK)
DISC = np.where(RANK <= 10,1/np.log2(1+RANK),0.)


def newton(history,kind):
    beta = np.zeros(7)
    if len(history)<6:
        return beta
    for _ in range(20):
        grad = beta.copy()
        hess = np.eye(7)
        for end,x,y,pos in history:
            score = OFF[pos]+x@beta
            if kind=='S':
                p = softmax(score)
                residual = p - y/y.sum()
                curvature = np.diag(p) - np.outer(p,p)
            else:
                i,j = np.where(y[:,None] & (~y)[None,:])
                w = np.abs(DISC[pos[i]]-DISC[pos[j]])
                w = w/w.sum() if w.sum() else np.full(len(i),1/len(i))
                p = expit(score[j]-score[i])
                signs = np.eye(len(y))[j]-np.eye(len(y))[i]
                residual = signs.T@(w*p)
                curvature = signs.T@((w*p*(1-p))[:,None]*signs)
            grad += x.T@residual/len(history)
            hess += x.T@curvature@x/len(history)
        if np.linalg.norm(grad) < 1e-12:
            return beta
        beta -= np.linalg.solve(hess,grad)
    raise ArithmeticError('Newton non convergente')


def rank_r(orig):
    # The index in orig is the zero-based ET90 position in the first twenty.
    keys = [(int(rank)*position,position) for position,rank in enumerate(orig,1)]
    return [position-1 for product,position in sorted(keys)]


def frozen(f,y,days):
    clock = Path('et131/lock/clock.csv')
    assert hashlib.sha256(clock.read_bytes()).hexdigest() == 'bad764795ecdaa9be66d614cbb0cb3e1ee5e083e48e9833a7b80d15b39d3b886'
    reference = v.read(clock).set_index(v.K)
    histories, ranks, fits, late = [],[],[],[]
    ties, changes = 0, []
    last = None
    bydate = f.groupby(v.K)
    book = v.read(B/'clock.csv').fillna({'last':''}).set_index(v.K,verify_integrity=True)
    for m,d,g,s,order,r in v.forecasts(f,days):
        if last != m:
            bars = data(m)
            last, wait, histories, quarter = m, [], [], ''
        day = days.loc[(m,d)]
        if day.cut != quarter:
            quarter = day.cut
            for end,idx,x in wait:
                if end >= quarter:
                    continue
                label = y.loc[idx]
                ix = np.flatnonzero(label.valid.to_numpy())
                hits = label.up.to_numpy()[ix]
                if 0 < hits.sum() < len(ix):
                    histories.append((end,x[ix],hits,ix))
            wait = [item for item in wait if item[0]>=quarter]
            weights = {}
            for key in ('P','S'):
                beta = newton(histories,key)
                weights[key] = beta
                maturity = max([end for end,*_ in histories],default='')
                assert maturity < quarter
                fits.append([m,quarter,key,len(histories),maturity,*beta])
        allrows = bydate.get_group((m,d))
        features, meta = design(allrows,bars)
        assert meta['prev']<d
        assert all(reference.at[(m,d),k]==val for k,val in meta.items())
        if meta['prev']>day.known:
            late.append((m,d[:7]))
        top = order.ET90.nsmallest(20).index
        design20 = pd.DataFrame(features,index=allrows.index[allrows.ok]).loc[top].values
        orig = -np.log(order.loc[top,'ORIG'].to_numpy())
        z = np.clip((orig-orig.mean())/orig.std(ddof=0),-3.,3.)
        x = np.column_stack((design20,z))
        rec = book.loc[(m,d)]
        assert rec['last']==maturity and rec.known==day.known and rec.cut==quarter
        assert rec.prev==meta['prev'] and rec.late==(meta['prev']>day.known)
        assert meta['xhash']==rec.xhash and rec.n==len(g)
        assert hashlib.sha256(x[np.argsort(top)].round(10).tobytes()).hexdigest()==rec.design
        if day.complete:
            assert d < day.end
            wait.append((day.end,top,x))
        pred = {key:OFF+x@beta for key,beta in weights.items()}
        pred['M'] = (pred['P']+pred['S'])/2
        variant = pd.DataFrame({key:order.ET90.copy() for key in NEW})
        for key in NEW:
            if key=='R':
                idx = rank_r(order.loc[top,'ORIG'])
                # Compare with the former implementation for the audit only.
                products = order.loc[top,'ORIG'].to_numpy()*RANK
                ties += int(len(set(products)) < len(products))
                old = np.argsort(np.log(RANK)-orig,kind='stable')
                assert np.array_equal(products[idx],products[old])
                if not np.array_equal(idx,old):
                    diff = RANK[old!=idx]
                    changes.append((m,d,diff.tolist()))
                    for cutoff in ([2,5,10] if d>='2024' else [2,10]):
                        assert set(idx[:cutoff])==set(old[:cutoff])
            else:
                idx = np.argsort(-pred[key],kind='stable')
            variant.loc[top[idx],key] = RANK
            assert np.array_equal(variant[key].sort_values().values,np.arange(1,len(g)+1))
            assert (variant[key].le(20)==order.ET90.le(20)).all()
        assert hashlib.sha256(variant[NEW].to_numpy(dtype='<i4').T.tobytes()).hexdigest()==rec.ranks
        ranks.append(variant)
    assert len(fits)==120 and len(ranks)==174
    print('Piani con parità in R',ties,'Piani modificati',len(changes),'Posti modificati',sum(len(p) for _,_,p in changes))
    print(changes)
    return pd.concat(ranks).sort_index(),fits,late


def compare(frame,name,key,folder=B):
    a = frame.set_index(key,verify_integrity=True).sort_index()
    b = v.read(folder/(name+'.csv')).set_index(key,verify_integrity=True).sort_index()
    pd.testing.assert_frame_equal(a,b[a.columns],check_dtype=False,check_exact=False,atol=1e-12,rtol=0)
    print(name,len(a),'righe verificate')


def summarize(table,late):
    test = table.month.ge('2024')
    main = table[test & table.main].copy()
    main['late'] = [(m,d) in late for m,d in zip(main.market,main.month)]
    keys = ['market','model']
    known = main[~main.late].groupby(keys,as_index=False).agg(
        months=('month','size'),ndcg=('ndcg','mean'),up10=('up10','sum'),down10=('down10','sum'))
    compare(known,'known',keys)
    common = set.intersection(*(set(main[main.market==m].month) for m in v.M))
    groups = {'main':main,'dev':table[~test & table.main],'whole':table[table.main],
              'common':main[main.month.isin(common)],'sensitivity':table[test & table.informative],
              'complete10':table[test & table.full],'no_up':table[test & table.full & ~table.informative]}
    for year in ['2024','2025','2026']:
        groups[year] = main[main.month.str.startswith(year)]
    pieces = []
    means = ['ndcg','ap','auc','net2','net5','net10','pair']
    counts = ['up2','down2','up5','down5','up10','down10','pairs','miss','same_order','same10','same_head']
    for name,panel in groups.items():
        by = panel.groupby(keys)
        frame = pd.concat([by[means].mean(),by[counts].sum(),by.size().rename('months'),
                           by.pair.count().rename('pair_months')],axis=1)
        pieces.append(frame.assign(sample=name).reset_index())
    compare(pd.concat(pieces),'summary',keys+['sample'])
    return main


def score(f,y,days,ranks,late):
    table,_ = v.measures(f,y,days,ranks)
    compare(table,'monthly',['market','month','model'])
    main = summarize(table,late)
    bands = v.inference(main,seed=133,methods=[('M',k) for k in ['L07','ET90','VOL','ORIG','R']])
    compare(bands,'bands',['market','model','ref','block'])
    changes = []
    eligible = set(zip(main.market,main.month))
    for m,d,g,s,order,r in v.forecasts(f,days):
        if (m,d[:7]) not in eligible:
            continue
        for model in NEW:
            new = ranks.loc[g.index,model]
            for k in (2,5,10):
                arrivals = new.index[(new<=k) & (order.ET90>k)]
                exits = new.index[(new>k) & (order.ET90<=k)]
                assert len(arrivals)==len(exits)
                rec = dict(market=m,month=d[:7],model=model,k=k,changes=len(arrivals))
                for label in ('up','dn'):
                    rec['added_'+label] = int(y.loc[arrivals,label].sum())
                    rec['lost_'+label] = int(y.loc[exits,label].sum())
                changes.append(rec)
    c = pd.DataFrame(changes)
    compare(c,'changes',['market','month','model','k'])
    print(c[(c.k==10)&(c.model=='M')].groupby('market').sum(numeric_only=True))
    print(bands[bands.block==6].to_string(index=False))


def diagnostic():
    table = v.read(B/'monthly.csv')
    main = table[table.main & table.month.ge('2024')]
    pairs = list(itertools.combinations(['R','M','P','S','L07','ET90','VOL','ORIG'],2))
    bands = v.inference(main,seed=1331,methods=pairs)
    assert len(bands)==252
    compare(bands,'bands',['market','model','ref','block'],Path('et132/c'))
    print(bands[(bands.lo>0)|(bands.hi<0)].to_string(index=False))
    # Decode the frozen scores from the 2**10 possible binary top-ten lists.
    # No retraining, individual outcomes or archive of instrument names.
    masks = np.array(list(itertools.product([0,1],repeat=10)))
    gains = masks@DISC[:10]
    assert np.diff(np.sort(gains)).min()>2e-12
    coverage = v.read(B/'coverage.csv').set_index(['market','month'])
    rows = []
    for (m,t),sub in main.groupby(['market','month']):
        ideal = DISC[:int(coverage.loc[(m,t),'up'])].sum()
        a = sub.set_index('model')
        ids = np.abs(a.ndcg.values[:,None]*ideal - gains).argmin(axis=1)
        np.testing.assert_allclose(gains[ids]/ideal,a.ndcg,rtol=0,atol=1e-12)
        for k in (2,5,10):
            np.testing.assert_array_equal(masks[ids,:k].sum(axis=1),a['up'+str(k)])
        a['first2'] = masks[ids,:2]@DISC[:2]/ideal
        a['rest'] = masks[ids,2:]@DISC[2:10]/ideal
        stats = a[['ndcg','first2','rest','up2','down2','up10','down10']].rename(columns={'ndcg':'delta'})
        differences = stats.rsub(stats.loc['R']).drop(index='R')
        rows.append(differences.assign(market=m,month=t).rename_axis('other').reset_index())
    parts = pd.concat(rows,ignore_index=True)
    compare(parts,'parts',['market','month','other'],Path('et132/c'))
    keys = ['market','other']
    grouped = parts.groupby(keys)
    out = grouped[['delta','first2','rest']].mean().join(grouped[['up2','down2','up10','down10']].sum())
    out['n'] = grouped.size()
    for year in ['2024','2025','2026']:
        out['omit'+year] = parts[~parts.month.str.startswith(year)].groupby(keys).delta.mean()
    compare(out.reset_index().rename(columns={'other':'ref'}),'contributions',['market','ref'],Path('et132/c'))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--score',action='store_true')
    parser.add_argument('--diagnostic',action='store_true',help='ET133B da soli punteggi depositati')
    args = parser.parse_args()
    if not __debug__:
        raise RuntimeError('Eseguire senza -O')
    if args.diagnostic:
        diagnostic()
        if not args.score:
            sys.exit(0)
    f,y,days = v.check_sources()
    ranks,fits,late = frozen(f,y,days)
    saved = v.read(B/'orders.csv.gz').set_index('row')
    pd.testing.assert_frame_equal(ranks,saved,check_exact=True,check_dtype=False)
    fit = v.read(B/'fit.csv').fillna({'last':''})
    keys = ['market','cut','model','months','last']
    ours = pd.DataFrame(fits,columns=keys+['r5','r16','r42','persist','accel','intra','orig'])
    a,b = [x.set_index(keys,verify_integrity=True).sort_index() for x in (ours,fit)]
    pd.testing.assert_frame_equal(a,b,check_dtype=False,check_exact=False,atol=1e-7,rtol=0)
    print('Massimo scarto assoluto coefficienti',np.abs(a-b).max().max())
    print('Ordini e stime',len(ranks),len(fits),late)
    if args.score:
        score(f,y,days,ranks,late)
