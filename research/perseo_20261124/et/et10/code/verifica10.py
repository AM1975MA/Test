from misure10 import *
from scipy.stats import hypergeom
import hashlib
def persistence(y):
    a=read(R/'cadute.csv.gz')
    a=a[a.eligible & (pd.to_datetime(a['first'])<a.date)]
    core=y[y.scenario=='base'].copy()
    a=a.merge(core[['market','date','ticker']].assign(held=True),on=['market','date','ticker'],how='left')
    rows=[]
    for scope,x in [('book',core),('panel',a),('extra',a[a.held.isna()])]:
        z=x[x.persistent.notna()]
        for sample,g in [('all',z),('early',z[z.date.dt.year<2025]),('late',z[z.date.dt.year>=2025]),('first',episodes(z))]:
            for r in FILTERS:
                for m in ['All']+MARKETS:
                    t=g if m=='All' else g[g.market==m]
                    if len(t)==0:continue
                    dist=np.array([1.])
                    for _,b in t.groupby('market'):
                        n=len(b);act=b[r].sum();threat=b.persistent.sum()
                        p=hypergeom.pmf(np.arange(1+int(min(act,threat))),n,int(threat),int(act))
                        dist=np.convolve(dist,p)
                    assert abs(dist.sum()-1)<1.e-7
                    N=int(t[r].sum());K=t.persistent.sum();hit=int(t.loc[t[r],'persistent'].sum())
                    rows.append(dict(scope=scope,sample=sample,market=m,rule=r,n=len(t),dates=t.date.nunique(),selected=N,cases=K,hit=hit,
                        precision=ratio(hit,N),recall=ratio(hit,K),prevalence=K/len(t),random_hit=dist@np.arange(len(dist)),frac_ge=dist[hit:].sum() if N and K else np.nan))
    save(pd.DataFrame(rows),'persistenza_estesa.csv')
def checks(y):
    assert hashlib.sha256((E/'Protocollo.md').read_bytes()).hexdigest()=='7f3d1b50482a680d808a97c7a1d3cb173bd4189fc58b7b691cc10b541411ab30'
    a=pd.read_csv(R/'conti.csv');f=read(R/'ordini.csv.gz');s=read(R/'stop.csv.gz')
    assert len(a)==144 and a['ref'].count()==48 and a['prefix'].count()==36
    assert a['ref'].max()<1.e-7 and a['prefix'].max()<1.e-7 and a['error'].max()<1.e-7 and a.positions.max()<=2 and a.min_cash.min()>-1.e-7
    assert len(y)==260 and y.error.max()<1.e-7
    checks=[]
    for m in MARKETS:
        c=data(m);q=c.q;px=pd.DataFrame(q['O'],columns=q['tickers'],index=c.days)
        orig=read(R/(m+'_serie.csv.gz')).set_index('date')
        reference=read(D/(m+'_ref.csv.gz')).set_index('date')
        assert len(reference.columns)==24 and reference.index.equals(orig.index)
        for k in reference:np.testing.assert_allclose(orig[k],reference[k],atol=1.e-7,rtol=0)
        for r in RULES:
            for sc,(bps,lag,slip) in CASES.items():
                b=f[(f.market==m)&(f.rule==r)&(f.scenario==sc)]
                nav=flussi.reconcile(px,b,bps)['nav'][c.start:]
                ref=orig[r+'__'+sc].values
                err=np.max(abs(ref-nav));assert err<1.e-7
                z=a[(a.market==m)&(a.rule==r)&(a.scenario==sc)].iloc[0]
                o=b[b.date>=BEGIN]
                assert len(o)==z.orders and (o.kind=='STOP').sum()==z.stops
                np.testing.assert_allclose(np.sum(o.fee),z.fees,atol=1.e-7)
                checks.append(dict(market=m,rule=r,scenario=sc,ref_max=float(abs(reference[r+"__"+sc]-nav).max()) if r+"__"+sc in reference else np.nan,orders2020=len(b),orders2022=len(o),max_error=err))
    save(pd.DataFrame(checks),'riconciliazione.csv')
    sel=y[y.scenario=='base'].copy()
    assert len(sel)==65 and sel.saved5.notna().sum()==63 and sel.persistent.notna().sum()==60
    assert sel.ET10.sum()==0
    assert (sel[['risk_E10','cost_E10','benefit_E10']].notna()).all().all()
    base=read(R/'occasioni.csv')
    assert base[base.scenario=='base'].why.value_counts().to_dict()=={'eligible':65,'protected':40,'gap':3}
    for r in ['F8','R8','F9','R9','ET10','Valore','DecileRischio','DecileValore']:
        z=sel.loc[sel[r]&sel.saved5.notna()]
        v=pd.read_csv(R/'protezione.csv').query("scenario=='base' and market=='All' and h==5 and metric=='saved' and rule==@r").iloc[0]
        np.testing.assert_allclose([len(z),z.saved5.sum(),z.saved5.clip(lower=0).sum()],[v.selected,v.net,v.captured],atol=1.e-10)
    print('accounting and prefixes',len(a),len(f),a.orders.sum(),len(s),len(y))
def attribute(y):
    # Revert the exact calendar decisions, not the full trigger logic on every day.
    pp=pred('TR')
    c=data('TR');ref=read(R/'TR_serie.csv.gz');rows=[]
    for new,old in [('R9','R8'),('F9','F8')]:
        k,ykey=new,old
        subset=y[(y.scenario=='base')&(y.market=='TR')&(y[new]!=y[old])]
        hold=pp[k].copy()
        idx=subset.k.unique()
        assert len(idx)==(2 if new=='R9' else 1)
        for i in [*idx,None]:
            ix=[i] if i is not None else idx
            pp[k][ix]=pp[old][ix]
            v,*_=simulate('TR','main',new,'base');v=v[c.start:]
            err=np.max(abs(v-ref[old+'__base'].values))
            if i is None:assert err<1.e-7
            rows.append(dict(rule=k,control=ykey,omitted=str(c.days[i].date()) if i is not None else 'all',max_gap=err,**metrics(c.days[c.start:],v)))
            pp[k][:]=hold
    save(pd.DataFrame(rows),'attribuzione_TR.csv')
if __name__=='__main__':
    y=read(R/'controfattuali.csv');persistence(y);checks(y);attribute(y)
def exact_TR():
    x=read(R/'controfattuali.csv')
    x=x[(x.scenario=='base')&(x.market=='TR')&x.saved5.notna()]
    rows=[]
    for rule in ['F8','R9','F9']:
        n=int(x[rule].sum())
        combos=np.array(list(itertools.combinations(range(len(x)),n)))
        for key in ['saved5','delta5']:
            v=x[key].to_numpy()
            dist=v[combos].mean(1);actual=v[x[rule]].mean()
            ge=(dist>=actual-1.e-12).sum()
            rows.append(dict(rule=rule,metric=key,n=len(x),selected=n,combos=len(dist),actual=actual,random=dist.mean(),as_good=ge,rate=ge/len(dist)))
    save(pd.DataFrame(rows),'esatto_TR.csv')
if __name__=='__main__':exact_TR()
