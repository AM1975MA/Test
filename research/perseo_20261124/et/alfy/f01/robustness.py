"""Post hoc stability checks. No change of models, data views or threshold."""
from evaluate_f import *
def overlap():
    mats={}
    for m in ['TR','EU']:
        a=pd.read_parquet(P/(m+'_members.parquet'))
        mats[m]={key:set(q.asset) for key,q in a[a.keep].groupby(['sid','view'],observed=True)}
    rows=[]
    d=pd.read_csv(P/'TR_dates.csv').query("phase=='post'")
    for row in d.itertuples():
        for v in views:
            x,y=[mats[m][row.sid,v] for m in ['TR','EU']]
            rows.append([row.date,v,row.H,len(x),len(y),len(x&y),len(x&y)/len(x|y)])
    a=pd.DataFrame(rows,columns=['date','view','H','TR','EU','common','Jaccard'])
    a.groupby(['view','H'])[['TR','EU','common','Jaccard']].median().to_csv(R/'overlap.csv')
    a.to_csv(P/'tr_eu.csv',index=False)
def evidence():
    ic=pd.read_parquet(P/'ic.parquet')
    sizes=[]
    for (m,v,h),q in ic.groupby(['market','view','H']):
        for tag,z in [('complete',q[q.complete]),('from2021',q[q.date.dt.year>=2021]),('through2025',q[q.date.dt.year<2026])]:
            for n in names:
                k=stats(z[n].values)
                l=stats(z[n].values-z.mom63.values)
                sizes.append([m,v,h,n,tag,k[0],k[1],k[5],l[1],l[5]])
    pd.DataFrame(sizes,columns=['market','view','H','score','sample','dates','rank_ic','t','delta','t_delta']).to_csv(R/'periods.csv',index=False)
    y=[]
    for m in ['TR','EU','USA']:
        s=pd.read_csv(P/(m+'_dates.csv')).query('phase=="post"')
        s['year']=pd.to_datetime(s.date).dt.year
        y.append(s.groupby(['market','H','year']).agg(n=('sid','size'),jaccard=('jaccard','mean'),med_research=('research','median'),
          med_stress=('stress','median'),low_overlap=('jaccard',lambda a:(a<.5).sum())))
    pd.concat(y).to_csv(R/'by_year.csv')
    rows=[]
    for m in ['TR','USA','EU']:
        f=pd.read_parquet(P/(m+'_features.parquet'))
        for v,b in f.groupby('view',observed=True):
            rows.append([m,v,len(b),b.asset.nunique(),b.spread_bps.isna().sum(),b.negative_estimate.sum(),
                b.spread_bps.median(),b.cost_1x_bps.median()])
    pd.DataFrame(rows,columns=['market','view','rows','assets','no_spread','negative_raw_estimate','median_spread_bp','median_side_cost_bp']).to_csv(R/'costs.csv',index=False)
if __name__=='__main__':overlap();evidence()
