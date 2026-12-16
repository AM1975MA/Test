"""Read previously frozen predictions. One performance observation per event."""
from core79 import *
from scipy.stats import rankdata
from itertools import product
def rho(x,y):
    if len(x)<2 or np.std(x)<1.e-14 or np.std(y)<1.e-14:return np.nan
    return np.corrcoef(rankdata(x),rankdata(y))[0,1]
def aggregate(f,key,name,stats):
    x=f.groupby(key,dropna=False)
    z=x[stats].mean().join(x.size().rename('n')).reset_index()
    save(z,name)
    return z
def main():
    db,meta=panel();save(meta,'coverage')
    pp=unpack('pred');aa=unpack('actions')
    pp={k:g.sort_values('position') for k,g in pp.groupby(D)}
    aa={(m,d[:7]):g.sort_values('action') for (m,d),g in aa.groupby(D)}
    picks=read('picks').set_index(['market','month','model'])
    with zipfile.ZipFile(next(P.glob('inputs/ETF/*_M5_*'))) as z:
        old=pd.read_csv(z.open('results/choices.csv.gz'),compression='gzip').query('arm=="D_LIST"').set_index(D)
    fc=[];rank=[];duels=[];mar=[];bydate=[];raw=[];cal=[];controls=[]
    for key in sorted(aa):
        t=db[key]; m,mo=key;g=pp[t.m,t.dt];a=aa[key]
        assert list(g.ticker)==list(t.ix) and (len(a)==len(t.sw)+1)
        if not t.fit or t.V[:10].sum()<8:continue
        info=dict(market=m,month=mo,date=t.dt)
        dates=dict(**info,full=t.V.all(),fallback=t.arch)
        flag=t.V&(np.arange(len(t.y))<10); subset=np.flatnonzero(flag)
        y=t.y[flag];mu=t.y[t.V].mean();yr=y-mu;median=np.median(t.y[t.V]);target=(y>median).astype(int)
        keep=dict(**dates); level=g.level.iat[0];home=g.home.iat[0]
        for k in ['ridge','local','lasso','mean','zero']:
            x=g[k].values[flag] if k!='zero' else np.zeros(len(y))
            err=(x-yr)**2
            keep['mse_'+k]=err.mean()
            fc.append(dict(**dates,model=k,mse=err.mean(),mae=abs(x-yr).mean(),bias=(x-yr).mean(),total=((x+level-y)**2).mean(),
                           total_zero=(y*y).mean(),total_home=((y-home)**2).mean()))
        muhat=g.forest.mean()
        for k in ['forest','logit','neutral','freq','same']:
            p=g[k].values[flag] if k in ['forest','logit','freq'] else np.full(len(y),.5 if k=='neutral' else muhat)
            keep['brier_'+k]=np.mean((p-target)**2)
            safe=np.clip(p,1.e-9,1-1.e-9)
            cal.append(dict(**dates,model=k,brier=keep['brier_'+k],logloss=-np.mean(target*np.log(safe)+(1-target)*np.log(1-safe)),
                            avg=p.mean(),hit=target.mean(),ties=int((y==median).sum())))
        for j,i in enumerate(subset):
            raw.append(dict(**dates,ticker=t.ix[i],position=i+1,isin=t.g['isin'].iat[i],macro=t.g.macro.iat[i],
                liquid=t.g.adv.iat[i]>=t.g.adv.median(),target=target[j],forest=g.forest.iat[i],logit=g.logit.iat[i],
                ridge=g.ridge.iat[i],lasso=g.lasso.iat[i],relative=yr[j],weight=1/len(y)))
        keep['et79']=keep['mse_ridge']-keep['mse_lasso']
        keep['et79p']=keep['brier_logit']-keep['brier_forest']
        disc=np.array([1.,1./np.log2(3)])
        if flag.sum()==10:
            rel=rankdata(y)/10
            for k in ['orig','ridge','local','mean','lasso','logit','forest','all','swap']:
                score=g[k].to_numpy()[:10];order=np.argsort(-score,kind='stable')
                first,second,third=order[:3];top=order[:2];two=y[top].mean()
                bias=(score[top]+level-y[top]).mean() if k in ['ridge','local','mean','lasso'] else np.nan
                rank.append(dict(**dates,model=k,ic=rho(score,y),ndcg=rel[top]@disc/(np.sort(rel)[-2:][::-1]@disc),
                          precision=(rel[top]>=.9).mean(),pair=two,delta_orig=two-y[:2].mean(),second_third=y[second]-y[third],
                          bias=bias,first=t.ix[first],second=t.ix[second]))
            oldrow=old.loc[t.m,t.dt] if (t.m,t.dt) in old.index else None
            if oldrow is not None and pd.notna(oldrow.known) and oldrow.known<t.dt:
                pi=t.ix.get_indexer([oldrow.a,oldrow.b])
                if min(pi)>=0 and t.V[pi].all() and np.isfinite(t.held).all():
                    controls.append(dict(**dates,dlist=t.y[pi].mean(),f7=t.held.mean(),orig=y[:2].mean(),
                         swap=t.y[np.argsort(-g['swap'].values[:10],kind='stable')[:2]].mean(),active=oldrow.active))
        if t.ready:
            i,j=t.sw.T
            ret=np.r_[0.,.5*(t.y[i]-t.y[j])]
            rnat=np.r_[0.,.5*(t.yn[i]-t.yn[j])]
            oknative=np.isfinite(t.yn[t.u]).all()
            delta={}
            for name in ['f7','orig','ridge','local','lasso','mean','logit','forest','all','swap']:
                if name=='f7':pre=final=0
                else:
                    pr=picks.loc[m,mo,name]
                    pre=int(np.flatnonzero(a.action==pr.pre)[0]);final=int(np.flatnonzero(a.action==pr.final)[0])
                val=ret[pre];delta[name]=val
                duels.append(dict(**dates,model=name,n=len(a)-1,action=a.action.iat[pre],final=a.action.iat[final],
                    gain=val,regret=ret.max()-val,after=ret[final],native=rnat[pre] if oknative else np.nan,
                    next_is_month=t.native==t.end,up=val>0,loss=val<0,miss=pre==0 and ret.max()>0,
                    best=ret.max(),winner=a.action.iat[ret.argmax()],error_change=max(0,-val),missed=ret.max() if pre==0 else 0))
            keep['et80']=delta['swap']-delta['all']
            b=a[a.projected].iloc[0];i=t.ix.get_loc(b.challenger);j=t.ix.get_loc(b.old)
            actual=b.weight*(t.y[i]-t.y[j]);net=actual-b.cost
            if np.isfinite(b.alpha) and np.isfinite(b.alpha_all):
                keep['et81']=(b.raw-actual)**2-(b.selected-actual)**2
                for rule in ['raw','selected','pooled','half','zero','historical']:
                    estimate=b[rule] if rule!='zero' else 0.
                    yes=(estimate-b.cost>1e-12 and not b.veto)
                    mar.append(dict(**dates,rule=rule,action=b.action,hat=estimate,actual=actual,cost=b.cost,veto=b.veto,
                        error=(estimate-actual)**2,mae=abs(estimate-actual),alpha=b.alpha,alpha_all=b.alpha_all,yes=yes,net=net,
                        accepted_gain=yes*net,wrong=yes and net<0,good=yes and net>0,missed=not yes and net>0,
                        refused_loss=not yes and net<=0))
        bydate.append(keep)
    save(bydate,'monthly');save(fc,'regression');save(cal,'probability');save(rank,'ranking');save(duels,'duels')
    save(mar,'margins');save(controls,'dlist');pack(pd.DataFrame(raw),'top10')
    f=aggregate(pd.DataFrame(fc),['market','model'],'reg_summary',['mse','mae','bias','total','total_zero','total_home'])
    b=aggregate(pd.DataFrame(cal),['market','model'],'prob_summary',['brier','avg','hit','logloss','ties'])
    agg=aggregate(pd.DataFrame(rank),['market','model'],'rank_summary',['ic','ndcg','precision','pair','delta_orig','second_third','bias'])
    d=aggregate(pd.DataFrame(duels),['market','model'],'duel_summary',['gain','regret','after','native','up','loss','miss','best','error_change','missed'])
    mm=aggregate(pd.DataFrame(mar),['market','rule'],'margin_summary',['error','mae','hat','actual','yes','good','wrong','missed','refused_loss','accepted_gain','alpha','alpha_all'])
    for z,col in [(f,'mse'),(b,'brier'),(agg,'ic'),(agg,'delta_orig'),(d,'gain'),(mm,'error')]:
        print(z.pivot(index='market',columns='model' if 'model' in z.columns else 'rule',values=col).round(7))
if __name__=='__main__':main()
