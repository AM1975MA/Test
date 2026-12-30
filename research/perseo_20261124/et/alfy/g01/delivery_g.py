"""Create small verification tables from the full local Parquet working set."""
from pathlib import Path
import numpy as np,pandas as pd,sys,hashlib,shutil,json
from noise_g import LEVELS,green
from evaluate_f import stats
from models import names
from panel_g import views
P=Path('private')
R=Path('results')
F=Path('../f01/private')
Q=P/'reference'
def validation(m,lev):
    p=P/str(lev)
    fields=['sid','asset','view','adv21','cost_1x_bps','spread_bps']
    f=pd.read_parquet(p/(m+'_features.parquet'),columns=fields)
    f.asset=f.asset.astype(str)
    out=[]
    for v in views:
        for h in (5,21):
            z=pd.read_parquet(p/f'{m}_{v}_{h}_scores.parquet',columns=['sid','asset','used','fwd','mom63','mix_resid'])
            z.asset=z.asset.astype(str)
            if m=='USA':assert not z.asset.isin(['FFR','BTF','WBND','FRAK']).any()
            u=z.merge(f[f.view.eq(v)],on=['sid','asset'],how='left',validate='1:1')
            assert len(u)==len(z) and u.adv21.ge(lev).all()
            out.append(u.assign(H=h))
    t=pd.concat(out,ignore_index=True)
    t.asset=t.asset.astype('category')
    t.view=t.view.astype(str)
    t.to_parquet(p/(m+'_validation.parquet'),index=False,compression='zstd')
    print(m,lev,len(t),flush=True)
def prepare():
    Path('frozen').mkdir(exist_ok=True)
    for code in ['models','evaluate_f','build_f','panel_f']:
        shutil.copyfile('../f01/'+code+'.py','frozen/'+code+'.py')
    for f in ['signal.csv','gate01F.json']:
        shutil.copyfile('../f01/results/'+f,R/('F2_'+f))
    check=[]
    for p in ['xeta','db']:
        name='private/'+p+'.parquet'
        old=pd.read_csv('../e01/private/inputs.csv').set_index('name').loc[name,'sha256']
        new=hashlib.sha256(Path(name).read_bytes()).hexdigest()
        assert old==new
        check.append([p,old])
    pd.DataFrame(check,columns=['source','sha256']).to_csv(R/'reference_checks.csv',index=False)
    b=[]
    a=pd.read_parquet(F/'ic.parquet')
    for m in ['TR','EU','USA']:
        path=(Q if m=='USA' else P)/'1000000'
        z=pd.read_parquet(path/(m+'_ic.parquet'))
        np.testing.assert_allclose(a.loc[a.market.eq(m),names],z[names],atol=1e-10)
        for tag in ['members','features','outcomes']+[v+'_'+str(h)+'_scores' for v in views for h in (5,21)]:
            f=m+'_'+tag+'.parquet'
            with open(path/f,'rb') as u,open(F/f,'rb') as w:
                h0=hashlib.file_digest(w,'sha256').hexdigest()
                h1=hashlib.file_digest(u,'sha256').hexdigest()
            if h0!=h1:
                pd.testing.assert_frame_equal(pd.read_parquet(path/f),pd.read_parquet(F/f),atol=1e-10,rtol=1e-10)
            b.append([m,tag,h0,h1,h0==h1,True])
    pd.DataFrame(b,columns=['market','table','F2','replica','identical','equivalent']).to_csv(R/'replication.csv',index=False)
    # The control predates the US quarantine. Keep separate for exact reconstruction.
    a.to_parquet(P/'F2_ic.parquet',index=False)
    c=pd.read_csv(P/'USA_initial.csv')
    b=c[c.gap.abs()>.5].drop_duplicates(['asset','date']).copy()
    assert set(b.asset)=={'FFR','WBND','FRAK','BTF'}
    b[['asset','date','gap','prior_close','open','close']].to_csv(P/'review_basis.csv',index=False)
    for f in ['USA_gaps.csv','EU_gaps.csv']:assert pd.read_csv(P/f).gap.abs().max()<.5
    k=[]
    for lev in LEVELS:
        frame=pd.read_parquet(Q/str(lev)/'USA_members.parquet')
        for ticker in b.asset:
            subset=frame[(frame.asset==ticker)&frame.keep]
            k.append([lev,ticker,len(subset),subset.sid.nunique()])
    pd.DataFrame(k,columns=['adv','ticker','selections_with_views','distinct_dates']).to_csv(R/'quarantine.csv',index=False)
def compare():
    table=pd.read_csv(R/'signal.csv')
    old=pd.read_csv(R/'F2_signal.csv')
    old['score']=np.where(old.model.eq('mom63'),'mom63',old.model+'_'+old.target)
    t=table.loc[table.adv==1000000].merge(old,on=['market','view','H','score'],validate='1:1',suffixes=['','_F2'])
    t['impact']=t.rank_ic-t.rank_ic_F2
    t[['market','view','H','score','rank_ic_F2','rank_ic','impact','n_F2','n','delta_F2','delta']].to_csv(R/'impact.csv',index=False)
    tc=pd.read_parquet(P/'top_costs.parquet')
    reports=[]
    for key,c in tc.groupby(['market','view','H']):
        for name,n in [('cost','observed'),('xlm','xlm_n')]:
            if name=='xlm' and key[0]=='USA':continue
            base=c[c.adv==1000000].set_index('sid')
            for lev in LEVELS:
                a=c[c.adv==lev].set_index('sid')
                pair=a.join(base,lsuffix='_a',rsuffix='_b',how='inner')
                for required in (5,10):
                    pair=pair[(pair[n+'_a']>=required)&(pair[n+'_b']>=required)]
                    reports.append([*key,lev,name,required,len(pair),pair[name+'_a'].mean(),pair[name+'_b'].mean(),
                        (pair[name+'_a']-pair[name+'_b']).mean()])
    pd.DataFrame(reports,columns=['market','view','H','adv','metric','min_observed','dates','average','average_base','difference']).to_csv(R/'paired_cost.csv',index=False)
    d=pd.read_parquet(P/'daily.parquet')
    d['year']=pd.to_datetime(d.date).dt.year
    d.groupby(['market','H','view','adv','year']).agg(n=('sid','size'),median_pre=('pre','median'),median_post=('post','median'),jaccard_vs_base=('jaccard','mean')).to_csv(R/'annual_breadth.csv')
if __name__=='__main__':
    green()
    for arg in sys.argv[1:]:
        if arg=='prepare':prepare()
        elif arg=='compare':compare()
        else:
            for lev in LEVELS:validation(arg,lev)
