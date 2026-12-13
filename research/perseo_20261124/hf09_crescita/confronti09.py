"""Exploratory HF09B • paired, point-in-time top/bottom trios and matched positive histories."""
from previsioni09 import *
from itertools import combinations

def allocation(score):
    x=np.asarray(score,float)
    assert np.isfinite(x).all() and len(x)==10
    cut=np.sort(x)[-3]
    too=x>cut
    same=x==cut
    weight=(too+same*((3-too.sum())/same.sum()))/3
    assert np.isclose(weight.sum(),1)
    return weight

def calc(ver):
    x=read(ver+'_singoli',True)
    groups=[];pairs=[]
    for (m,t),g in x[x.common].groupby(K):
        # Recover all 10 names, even when an endpoint is unavailable.
        g=x[(x.market==m)&(x.date==t)].sort_values('position').reset_index(drop=True)
        assert len(g)==10
        for key in ['G','G60']:
            high,low=allocation(g[key]),allocation(-g[key])
            valid=g.valid|(high+low==0)
            row=dict(market=m,date=t,key=key,version=ver,valid=valid.all())
            for field in TF+['R21','R63']:
                for name,w in [('upper',high),('lower',low),('diff',high-low)]:
                    row[name+'_'+field]=float(w@g[field].fillna(0.).to_numpy()) if valid.all() else np.nan
            groups.append(row)
        for i,j in combinations(range(10),2):
            a,b=g.iloc[i],g.iloc[j]
            if not (min(a.R63,b.R63)>0 and abs(a.R63-b.R63)<=.02 and abs(a.R21-b.R21)<=.02 and abs(a.G-b.G)>EPS):continue
            if a.G<b.G:a,b=b,a
            good=bool(a.valid and b.valid)
            pairs.append(dict(market=m,date=t,higher=a.position,lower=b.position,version=ver,valid=good,
               G=a.G-b.G,R21=a.R21-b.R21,R63=a.R63-b.R63,**{f:a[f]-b[f] if good else np.nan for f in TF}))
    return pd.DataFrame(groups),pd.DataFrame(pairs)

def report():
    groups=[]; matches=[]; stats=[]; summary=[]; matched=[]
    for ver in ['base','D2']:
        g,a=calc(ver)
        groups.append(g)
        matches.append(a)
        eligible=g.groupby(g.date.dt.strftime('%Y-%m')).valid.sum().eq(6)
        g['common']=g.date.dt.strftime('%Y-%m').isin(eligible.index[eligible])
        series={}
        for (m,k),v in g.groupby(['market','key']):
            common_rows=v[v.common]
            for f in TF:series[m,k,f]=bymonth_local(v,'diff_'+f)
            summary.append(dict(market=m,key=k,version=ver,months=len(common_rows),
                 **common_rows.filter(regex='^(upper|lower|diff)_').mean().to_dict()))
        mat=pd.DataFrame(series).reindex(GRID)
        mat.columns.names=['market','key','target']
        for start in ['2022-01','2023-01']:
            for block in (6,3,12):
                stats.append(common_bands(mat.loc[start:],block).reset_index().assign(start=start,version=ver))
        for m,v in a.groupby('market'):
            u=v[v.valid]
            day=u.groupby('date')[TF+['R21','R63','G']].mean()
            matched.append(dict(market=m,version=ver,eligible=len(v),n=len(u),months=len(day),**day.mean().to_dict()))
    save('B_terne',pd.concat(groups,ignore_index=True),True)
    save('B_matched',pd.concat(matches,ignore_index=True),True)
    save('B_sintesi',pd.DataFrame(summary))
    save('B_appaiati',pd.DataFrame(matched))
    save('B_bande',pd.concat(stats,ignore_index=True))
def bymonth_local(v,col):
    return pd.Series(v[col].to_numpy(),index=v.date.dt.strftime('%Y-%m'))
if __name__=='__main__':report()
