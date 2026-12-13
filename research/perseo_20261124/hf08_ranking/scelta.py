"""HF08 • deterministic pre-open tie breaks. No account outcomes in this module."""
from sorgenti import *
sys.path[:0]=[str(Path('../'+x).resolve()) for x in ('hf07_unica','hf_percorso')]
from unica import indicators,EPS
import conto06 as engine
sys.path.remove(str(Path('../hf_percorso').resolve()))
import ranking
MAIN=['Ordine','Vol','Stabilita','Insieme','Sempre']
ARMS=MAIN+['Stretta','Accordo']
ORDER=['Ordine','Vol','Stabilita','Insieme','Sempre','Stretta']
ID=K+['action']
def save(name,f,zip=False):
    f.to_csv(Path('results')/(name+('.csv.xz' if zip else '.csv')),index=False,
        compression=dict(method='xz',preset=3) if zip else None)

def groups(scores,factor=1.):
    x=np.asarray(scores,float)
    assert np.isfinite(x).all() and (np.diff(x)<=EPS).all()
    step=float(np.median(-np.diff(x)))
    if step<=EPS:return np.arange(len(x)),0.
    group=0; anchor=x[0]; ids=[]
    for score in x:
        if anchor-score>factor*step+EPS:
            group+=1; anchor=score
        ids.append(group)
    return np.array(ids),step

def measure(q):
    rows=[]
    for m,d in q.groupby('market'):
        with np.load(P/'corrette'/f'{m}.npz') as raw:
            dates=pd.DatetimeIndex(raw['dates'])
            symbols=pd.Index(raw['names'])
            close=raw['close']
        for r in d.itertuples():
            j=symbols.get_loc(r.ticker)
            k=dates.searchsorted(r.date)
            x=close[:k,j]
            ids=np.flatnonzero(np.isfinite(x)&(x>0))
            fields=indicators(x)
            assert dates[ids[-1]]<r.date
            rows.append(dict(row=r.Index,latest=dates[ids[-1]],gaps=64-(ids>=k-64).sum(),**(fields or {})))
    return pd.DataFrame(rows).set_index('row').sort_index()

def reorder(scores,metrics):
    x=pd.DataFrame(metrics)
    good=np.isfinite(x).all().all()
    v=(len(x)-x.rank(method='average'))/(len(x)-1)
    groups1,step=groups(scores)
    groups2,_=groups(scores,.5)
    out=pd.DataFrame(dict(group=groups1,narrow=groups2,scale=step,ready=bool(good and step>0),
                          Vol=v.vol21,Stabilita=v.drop(columns='vol21').mean(axis=1)))
    out['Ordine']=np.linspace(1.,0.,len(x))
    out['Insieme']=.5*(out.Vol+out.Stabilita)
    for name in ORDER:
        key=out.Insieme if name in ['Sempre','Stretta'] else out[name]
        sets=out.narrow if name=='Stretta' else (np.zeros(len(x)) if name=='Sempre' else out.group)
        pos=np.arange(1,len(x)+1)
        if out.ready.all():
            perm=np.lexsort((pos,-np.round(key.to_numpy(),12),sets))
            pos[perm]=np.arange(1,len(x)+1)
        out['rank_'+name]=pos
    return out

def features():
    q=pd.read_pickle('tmp/top.pkl')
    assert all((g.position.values==np.arange(1,11)).all() for _,g in q.groupby(K))
    a=measure(q)
    metrics=a.drop(columns=['gaps','latest'])
    quality=[reorder(g.score,metrics.loc[g.index].reset_index(drop=True)) for _,g in q.groupby(K)]
    z=q.join(a).join(pd.concat(quality,ignore_index=True))
    assert (z.position==z.rank_Ordine).all()
    assert z.groupby(K).size().eq(10).all() and z.ready.all()
    z['alias']=z.src.ne(z.ticker)
    z['gap_prev']=-z.groupby(K).score.diff()/z.scale
    assert (z.groupby(K).gap_prev.min()>=-EPS).all()
    cols=K+['position','source_rank','signal_date','rank_date','rank_known','plan_known','venue','alias','archive_fallback','gap_prev']
    save('classifiche',z[cols+list(a)+list(quality[0])],True)
    z.to_pickle('tmp/quality.pkl')
    return z

def budget(benefit,weight,valid):
    # A rejected action must never enter just because it would reduce fees.
    return np.where(valid&(benefit>EPS),.0025*weight*(1+benefit)/2.,-1.)

def proposals(z):
    s=pd.read_csv(S/'r01_previsioni.csv.gz',usecols=engine.FIELDS+['old_position'],parse_dates=['date','latest'],float_precision='round_trip')
    s=s.loc[s.date.lt(D)].sort_values(ID).reset_index(drop=True)
    assert s.date.ge(B).all() and s.fit.all() and len(s)==2619 and s.action.eq(0).sum()==174
    assert s.groupby(K).action.first().eq(0).all() and not s.duplicated(ID).any()
    f=z.set_index(H)
    a=s[s.action.ne(0)].copy()
    def side(k):
        return f.reindex(pd.MultiIndex.from_frame(a[K+[k]])).set_axis(a.index)
    old,new=side('old'),side('challenger')
    assert a.position.eq(new.position).all()
    ok=old.position.notna()
    assert a.loc[ok,'old_position'].eq(old.loc[ok,'position']).all()
    a['same']=ok&old.group.eq(new.group)
    a['half']=ok&old.narrow.eq(new.narrow)
    a['inside']=ok
    a['gap']=(new.score-old.score)/new.scale
    a['agree']=new.Vol.gt(old.Vol+EPS)&new.Stabilita.gt(old.Stabilita+EPS)
    a['missing64']=ok&((new.gaps>0)|(old.gaps>0))
    for arm in ARMS:
        key='Insieme' if arm in ['Stretta','Accordo','Sempre'] else arm
        pool=ok if arm=='Sempre' else (a.half if arm=='Stretta' else a.same)
        if arm=='Accordo':pool=pool&a.agree
        diff=new[key]-old[key]
        active=pool&old.ready.eq(True)&new.ready.eq(True)
        a[arm]=budget(diff,a.weight,active)
        if arm in ORDER:
            assert (a[arm].gt(0)==(active&new['rank_'+arm].lt(old['rank_'+arm])&diff.gt(EPS))).all()
    for col in ['same','half','inside','gap','agree','missing64']+ARMS:
        s[col]=a[col].reindex(s.index,fill_value=0. if col in ARMS+['gap'] else False)
    assert (s.cost.abs().dropna()<1).all()
    save('azioni',s.drop(columns=['old','challenger','keep']),True)
    rows=[]
    for (m,t),g in s.groupby(K):
        for arm in ARMS:
            proposal,action=ranking.choose(g.assign(net=g[arm]-g.cost),'net') if g.cost_ok.all() else (0,0)
            sel=g.set_index('action').loc[action]
            assert action==0 or sel[arm]>0
            rows.append(dict(market=m,date=t,arm=arm,n=len(g)-1,available=(g[arm]>0).sum(),
                    pre=proposal,choice=action,veto=proposal!=action,position=sel.position,old_position=sel.old_position,
                    weight=sel.weight,cost=sel.cost,missing=sel.missing64))
    common=pd.DataFrame(rows)
    save('scelte_comuni',common)
    print(common.assign(usable=common.available.gt(0),changed=common.choice.gt(0)).groupby(['market','arm'])[['usable','veto','changed']].sum())
    s.to_pickle('tmp/actions.pkl')
if __name__=='__main__':proposals(features())
