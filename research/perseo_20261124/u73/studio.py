"""U73: dati di gruppo prima del segnale, allenamento locale, join degli esiti dopo le scelte."""
import argparse
from pathlib import Path
import sys
import numpy as np
import pandas as pd
from scipy.stats import rankdata,spearmanr
HERE=Path(__file__).resolve().parent
PROJECT=HERE.parent
sys.path.insert(0,str(PROJECT/'u72'))
from studio72 import features,ranks,standard_market,trade_republic
from modello import logistic,predict,mix_group
from fonti import Conferme
U72=PROJECT/'u72/results'
OUT=HERE/'results'
MODELS=('U72','DIM','LOCALE','ESTERO','LOCALE2','ESTERO2','ANALOGHI')
SCHEMES={'DIM':2,'LOCALE':15,'ESTERO':19}
LOCAL_MEMBER=7


def build(m,month,rank,pool,x,ext):
    ids=np.flatnonzero((rank>0)&(month.groups>=0))
    assert np.isin(ids,pool).all()
    ids=ids[np.argsort(rank[ids])];groups=month.groups[ids]
    labels=np.unique(groups)
    n=len(m.families);raw=np.full((n,4),np.nan);raw[pool]=x[:,:4]-.5
    geom=np.zeros((len(labels),19));one=np.empty(len(labels),int);two=one.copy()
    member=np.zeros((n,LOCAL_MEMBER+3));sizes=np.zeros(len(labels),int)
    for j,c in enumerate(labels):
        tradable=ids[groups==c];a=tradable[0];b=tradable[min(1,len(tradable)-1)]
        group=pool[month.groups[pool]==c];one[j]=a;two[j]=b;sizes[j]=len(group)
        vals=raw[group];av=vals.mean(axis=0)
        covered=ext[group,2].astype(bool)
        # One external vote per economic family; a missing signal contributes zero.
        external=ext[group[covered],:2].mean(axis=0) if covered.any() else np.zeros(2)
        geom[j]=[np.log1p(len(group)),float(a!=b),1/np.sqrt(rank[a]),1/np.sqrt(rank[b]),
                 *raw[a,[0,1,3]],raw[b,0],raw[b,1],av[0],av[1],(vals[:,0]>0).mean(),(vals[:,1]>0).mean(),
                 vals[:,0].std(),vals[:,1].std(),*external,covered.mean(),ext[a,2]]
        for f in (a,b):
            member[f]=[1/np.sqrt(rank[f]),*raw[f],*(raw[f,:2]-av[:2]),*ext[f]]
    return dict(ids=ids,labels=labels,x=geom,a=one,b=two,diff=member[one]-member[two],sizes=sizes)


def evaluate_outcome(m,month,pool,lag):
    gross=np.log(m.execution[month.end+lag,month.reps[pool]]/m.execution[month.entry+lag,month.reps[pool]])
    pct=np.full(len(m.families),np.nan);pct[pool]=ranks(gross)
    good=np.isfinite(pct);best=np.zeros(len(pct),bool);best[good]=rankdata(-pct[good],method='min')<=2
    return pct,best


def training_examples(data,pct,best):
    a,b=data['a'],data['b'];known=np.isfinite(pct[a])&np.isfinite(pct[b]);new={}
    for name,hit in [('abs',best),('q',pct>=.75)]:
        any_hit=hit[a]|hit[b];valid=any_hit|known
        new[name]=(data['x'][valid],any_hit[valid].astype(float),np.ones(valid.sum()))
    valid=known&(a!=b)&(pct[a]!=pct[b])
    weight=1+3*(best[a]!=best[b]).astype(int)+((pct[a]>=.75)!=(pct[b]>=.75)).astype(int)
    new['pair']=(data['diff'][valid],(pct[a][valid]>pct[b][valid]).astype(float),weight[valid])
    return new


def analog_weights(past,current):
    votes=[];neighbors=[]
    for source in past[0]['foreign_states']:
        ix=[i for i,r in enumerate(past) if r['foreign_states'][source] is not None]
        if not ix:
            continue
        states=np.stack([past[i]['foreign_states'][source] for i in ix])
        sd=np.maximum(states.std(axis=0),.05)
        distance=np.mean(((states-current)/sd)**2,axis=1)
        nearest=np.argsort(distance,kind='stable')[:8]
        rates=np.zeros(len(past))
        for n in nearest:
            j=ix[n];rates[j]=1/len(nearest)
            neighbors.append(dict(source=source,historic=past[j]['date'],end=str(past[j]['end'].date()),
                                  distance=distance[n],local_state='|'.join(map(str,current)),
                                  source_state='|'.join(map(str,states[n]))))
        votes.append(rates)
    w=np.full(len(past),1/len(past))
    return (.5*w+.5*np.mean(votes,axis=0) if votes else w),neighbors


def train(history,month_weights=None):
    params={}
    for scheme,ncol in SCHEMES.items():
        if month_weights is not None and scheme!='ESTERO':
            continue
        for target in ('abs','q','pair'):
            if scheme=='DIM' and target=='pair':
                continue
            k=(LOCAL_MEMBER if scheme=='LOCALE' else LOCAL_MEMBER+3) if target=='pair' else ncol
            records=[(r[target][0][:,:k],*r[target][1:]) for r in history]
            params[scheme if month_weights is None else 'ANALOGHI',target]=logistic(records,paired=target=='pair',month_weights=month_weights)
    return params


def full_order(rank,groups,data,gorder,swap,ids):
    # Move group leaders to the original leader slots while preserving member gaps.
    moving=rank.astype(float).copy()
    a,b=data['a'],data['b'];labels=data['labels'];anchors=np.sort(rank[a])
    delta=np.zeros(len(labels));delta[gorder]=anchors-rank[a[gorder]]
    fam=data['ids'];moving[fam]+=delta[np.searchsorted(labels,groups[fam])]
    sa=a[swap];sb=b[swap]
    moving[sa],moving[sb]=moving[sb].copy(),moving[sa].copy()
    return ids[np.lexsort((rank[ids],moving[ids]))]


def run(m,external,out):
    saved=np.load(U72/f'RANK_FINALE_{m.label}.npz');dates=list(saved['dates'])
    assert np.array_equal(saved['families'],m.families)
    old=pd.read_csv(U72/f'FINALE_{m.label}.csv.gz').set_index(['date','lag'])
    cutoffs=pd.read_csv(U72/f'FIT_{m.label}.csv.gz').set_index('date')
    cube={v:np.zeros_like(saved['FINALE100']) for v in MODELS if v!='U72'}
    rows=[];votes=[];audit=[];coef=[];coverage=[];groups_out=[];hist=[];last=None;similar=[]
    for month in m.months:
        day=m.dates[month.entry];stamp=str(day.date())
        if stamp not in dates:
            continue
        t=dates.index(stamp);sig=m.dates[month.entry-1];cut=pd.Timestamp(cutoffs.loc[stamp,'cutoff'])
        rank=saved['FINALE100'][t];ids=np.flatnonzero(rank>0)
        pool,state,x=features(m,month,month.entry-1)
        ext,v=external.resolve(m,month,pool,sig,stamp);votes+=v
        d=build(m,month,rank,pool,x,ext)
        gx=d['x'];a,b=d['a'],d['b'];labels=d['labels'];prior=rank[a]
        past=[r for r in hist if r['end']<cut][-48:]
        active=len(past)>=8
        foreign_states={mk:external.source(mk,sig)[1] for mk in external.markets if mk!=m.label}
        if cut!=last:
            params=train(past) if active else {}
            recalls=[]
            if active:
                month_weights,recalls=analog_weights(past,state)
                params.update(train(past,month_weights))
            for (method,target),value in params.items():
                if value is not None:
                    w,mu,sd,_=value
                    fmt=lambda vs:'|'.join(f'{v:.13g}' for v in vs)
                    coef.append(dict(market=m.label,cutoff=str(cut.date()),model=method,objective=target,
                                     coefficients=fmt(w),center=fmt(mu),scale=fmt(sd)))
        similar.extend(dict(market=m.label,date=stamp,fit_cutoff=str(cut.date()),**r) for r in recalls)
        last=cut
        results={};clog={};model_prob={}
        for name in MODELS:
            scheme=name.rstrip('2') if name in ('LOCALE2','ESTERO2') else name
            baseline=(name=='U72' or not active)
            swap=np.zeros(len(a),bool)
            if baseline:
                order=np.argsort(prior)
            else:
                gcol=SCHEMES.get(scheme,SCHEMES['ESTERO'])
                pr=[predict(params[scheme,tg],gx[:,:gcol]) for tg in ('abs','q')]
                model_prob[scheme]=pr
                value=mix_group(*pr,prior)
                order=np.lexsort((prior,-value))
                if name.endswith('2') or name=='ANALOGHI':
                    ncol=LOCAL_MEMBER if scheme=='LOCALE' else LOCAL_MEMBER+3
                    mdl=params[scheme,'pair']
                    if mdl is not None:
                        swap=(a!=b)&(predict(mdl,d['diff'][:,:ncol])<.5)
            lead=np.where(swap,b,a);win=order[:2];pair=lead[win]
            rorder=full_order(rank,month.groups,d,order,swap,ids)
            ror=np.zeros(len(rank),int);ror[rorder]=np.arange(1,len(rorder)+1)
            assert len(set(month.groups[pair]))==2 and len(set(m.families[pair]))==2
            if baseline:
                np.testing.assert_array_equal(ror,rank)
                assert list(m.names[month.reps[pair]])==list(old.loc[(stamp,0),['a','b']])
            if name in cube:
                cube[name][t]=ror
            if name.endswith('2') and name!='U72':
                np.testing.assert_array_equal(win,clog[scheme])
            results[name]=(pair.copy(),ror,win);clog[name]=win
        audit.append(dict(market=m.label,date=stamp,signal=str(sig.date()),cutoff=str(cut.date()),
                     train=len(past),active=active,last_end=str(past[-1]['end'].date()) if past else '',
                     source_votes=len(v),all_families=len(pool),scored=len(ids),groups=len(a),
                     groups_with_two=int((a!=b).sum()),groups_foreign=int((gx[:,17]>0).sum())))
        for j,g in enumerate(labels):
            rec=dict(date=stamp,cluster=g,size=d['sizes'][j],a=m.names[month.reps[a[j]]],b=m.names[month.reps[b[j]]],
                     n_candidates=1+int(a[j]!=b[j]),foreign_share=gx[j,17])
            for nm in (*SCHEMES,'ANALOGHI'):
                if nm in model_prob:
                    rec[nm+'_p2']=model_prob[nm][0][j];rec[nm+'_pq']=model_prob[nm][1][j]
            groups_out.append(rec)
        # Predictions and group probabilities now fixed. Only here join realised outcomes.
        for lag in (0,1):
            pct,best=evaluate_outcome(m,month,pool,lag);ok=np.isfinite(pct[ids])
            if lag==0:
                known=np.isfinite(pct[a])&np.isfinite(pct[b])
                for j,rec in enumerate(groups_out[-len(labels):]):
                    for label,won in [('abs',best),('q',pct>=.75)]:
                        outcome=won[a[j]] or won[b[j]]
                        rec['y_'+label]=float(outcome) if outcome or known[j] else np.nan
            for name,(pair,ror,win) in results.items():
                sec=m.names[month.reps[pair]];gr=month.groups[pair];p=pct[pair]
                ic=spearmanr(-ror[ids][ok],pct[ids][ok]).statistic
                if name=='U72':
                    ref=old.loc[(stamp,lag)]
                    assert ref.hit==(p>=.75).sum() and ref.strict2==best[pair].sum() and ref.known==np.isfinite(p).sum()
                    # U72 stored Spearman on raw scores where ties precede ordinal output.
                    # Evaluate both with the archived complete ordinal order for uniformity.
                rows.append(dict(market=m.label,date=stamp,end=str(m.dates[month.end].date()),lag=lag,model=name,
                           a=sec[0],b=sec[1],cluster_a=gr[0],cluster_b=gr[1],bought=2,known=int(np.isfinite(p).sum()),
                           strict2=int(best[pair].sum()),hit=int((p>=.75).sum()),ic=ic,
                           pct_a=p[0],pct_b=p[1],group1_foreign=gx[win[0],17]>0,group2_foreign=gx[win[1],17]>0,
                           challenger=int((pair!=a[win]).sum()),groups_with_winner=int((best[a[win]]|best[b[win]]).sum())))
                for covered in (0,1):
                    for nc in (1,2):
                        mask=((gx[win,17]>0)==covered)&((1+(a[win]!=b[win]).astype(int))==nc)
                        coverage.append(dict(market=m.label,date=stamp,lag=lag,model=name,covered=covered,candidates=nc,
                                             slots=mask.sum(),known=np.isfinite(p[mask]).sum(),strict2=best[pair[mask]].sum(),hit=(p[mask]>=.75).sum()))
            if lag==0:
                hist.append(dict(end=m.dates[month.end],date=stamp,foreign_states=foreign_states,**training_examples(d,pct,best)))
    np.savez_compressed(out/f'RANK_{m.label}.npz',dates=saved['dates'],families=m.families.astype(str),**cube)
    for key,records in [('MESI',rows),('VOTI',votes),('FIT',audit),('PESI',coef),('COPERTURA',coverage),('GRUPPI',groups_out),('PRECEDENTI',similar)]:
        pd.DataFrame(records).to_csv(out/f'{key}_{m.label}.csv.gz',index=False,float_format='%.10g',compression={'method':'gzip','mtime':0})


def load_markets(inputs,tr):
    return {'USA':standard_market('USA',inputs),'EU':standard_market('EU',inputs),'TR':trade_republic(tr)}


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--inputs',required=True,type=Path);cli.add_argument('--tr-prezzi',required=True,type=Path)
    cli.add_argument('--out',default=OUT,type=Path);opt=cli.parse_args()
    opt.out.mkdir(exist_ok=True,parents=True);markets=load_markets(opt.inputs,opt.tr_prezzi);cross=Conferme(markets,opt.inputs,PROJECT)
    pd.DataFrame(cross.mapping).to_csv(opt.out/'MAPPATURA.csv.gz',index=False,compression={'method':'gzip','mtime':0})
    for name,m in markets.items():
        print(name,flush=True);run(m,cross,opt.out)
