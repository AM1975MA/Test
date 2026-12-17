"""Evaluate the frozen archive. A direction is an option, not an independent date."""
from predict96 import *
RULES=['full','only','free','smaller','keep']
def decisions(g):
    for (m,dt),a in g.groupby(K,sort=False):
        assert len(a)==2 and a.ok.nunique()==1
        good=a.ok.iat[0];best=max(0.,a.net.max()) if good else np.nan
        for rule in RULES:
            side=0 if rule=='keep' else int(a[rule].iat[0])
            assert not side or a.reason.iat[0]=='ok'
            b=a[a.side==side].iloc[0] if side else a.iloc[0]
            vals={k:(b[k] if side else 0.) if good else np.nan for k in Y+['net','fee','other','fixed','cost','net_hat','required','margin','gross']}
            gain=vals['net']
            yield dict(market=m,date=dt,rule=rule,valid=good,reason=b.reason,side=side,
                        sell=b.sell if side else '',buy=b.buy if side else '',best=best,
                        regret=best-gain,missed=best if not side else 0.,**vals)
def main():
    p=get('predictions');y=get('targets')
    stats=[];cal=[];summ=[]
    for scope in ['native','monthly']:
        a=p.merge(y[y.scope==scope],on=ID,how='left',validate='1:1')
        a['ok']=a.reason.eq('ok')&a.valid.eq(True)&a.net.notna()
        d=pd.DataFrame(decisions(a));assert len(d)==174*5
        raw=a[a.ok].copy()
        assert raw.groupby(K).size().eq(2).all() and raw.net_hat.notna().all()
        raw['mse']=1e8*(raw.net-raw.net_hat)**2
        raw['vs_zero']=1e8*raw.net**2-raw.mse
        raw['vs_quote']=1e8*(raw.net+raw.cost)**2-raw.mse
        raw['error_bp']=1e4*(raw.net_hat-raw.net)
        if scope=='native':
            put(raw.groupby(['market','month'],as_index=False)[['mse','vs_zero','vs_quote']].mean(),'predictive')
            put(d,'decisions')
        for sample,first in [('own','2022'),('since24','2024')]:
            for m,g in raw[raw.date>=first].groupby('market'):
                stats.append(dict(scope=scope,sample=sample,market=m,n=len(g)//2,
                    mse=g.mse.mean(),vs_zero=g.vs_zero.mean(),vs_quote=g.vs_quote.mean(),
                    rmse=np.sqrt(g.mse.mean()),rmse_zero=np.sqrt((g.mse+g.vs_zero).mean()),
                    mae=g.error_bp.abs().mean(),bias=g.error_bp.mean(),hit=(g.net*g.net_hat>0).mean(),
                    cor=g.net.corr(g.net_hat),days=g.days.mean()))
                if sample=='own':
                    bins=pd.cut(g.net_hat*1e4,[-np.inf,-50,0,50,np.inf],right=False)
                    for bi,w in g.groupby(bins,observed=True):
                        cal.append(dict(scope=scope,market=m,interval_bp=str(bi),n=len(w),pred_bp=w.net_hat.mean()*1e4,
                            real_bp=w.net.mean()*1e4,positive=(w.net>0).mean()))
            for (m,rule),b in d[d.date>=first].groupby(['market','rule'],sort=False):
                h=b[b.valid];s=h[h.side!=0]
                summ.append(dict(scope=scope,sample=sample,market=m,rule=rule,plans=len(b),eligible=b.reason.eq('ok').sum(),
                    valid=len(h),attempts=b.side.ne(0).sum(),trades=len(s),wins=(s.net>1e-12).sum(),losses=(s.net< -1e-12).sum(),
                    missed=(h.missed>1e-12).sum(),miss_bp=h.missed.sum()*1e4,regret_bp=h.regret.mean()*1e4,
                    oracle_bp=h.best.mean()*1e4,avg_bp=h.net.mean()*1e4,per_move_bp=s.net.mean()*1e4,
                    no_three_bp=h.net.sort_values().iloc[:-3].mean()*1e4,
                    **{k+'_bp':h[k].sum()*1e4 for k in ['net','fee','other','fixed','cost','net_hat']+Y}))
    put(stats,'scores');put(cal,'calibration');put(summ,'attribution')
    for key in ['scores','attribution']:
        v=get(key).query('scope=="native" and sample=="own"')
        print(v.round(3).to_string(index=False))
if __name__=='__main__':main()
