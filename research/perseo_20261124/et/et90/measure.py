"""Evaluate only locked probabilities. Each month has the same total weight in the primary comparison."""
from predict import *
def annotate(f,db,clock):
    def score(r):
        t=db[r.market,r.month];assert t.dt==r.date
        if not t.fit:return [False,np.nan,np.nan,np.nan]
        med=np.median(t.y[t.V])
        if r.slot<0:
            assert t.ix[r.position-1]==r.ticker
            y=t.y[r.position-1]
        else:
            assert t.selected[r.slot]==r.ticker
            y=t.held[r.slot]
        return [bool(np.isfinite(y) and r.ok),med,y,y-med]
    f=f.merge(clock[K+['fallback']],on=K,validate='m:1')
    f[['scored','median','ret','relative']]=pd.DataFrame([score(r) for r in f.itertuples()],index=f.index)
    f['win']=f.relative.ge(.05).where(f.scored)
    f['lose']=f.relative.le(-.05).where(f.scored)
    f['clean']=~(f.fallback|f.fallback_high)
    return f
def forensics(p,top):
    r=previous('et87/out/results')
    left=['scored','median','ret','relative','target','full_chosen']
    pd.testing.assert_frame_equal(p.set_index(ID)[left].sort_index(),r.set_index(ID)[left].sort_index())
    p['weighted']=p.target*p.ret
    p['top5']=p.weighted.gt(0)&p[p.scored].groupby('market').weighted.rank(method='first',ascending=False).le(5)
    s=read('swaps').merge(previous('et83/out/events')[K+['old','challenger','status','gross','net']],on=K+['old','challenger'],validate='1:1')
    for who,f in [('old',p),('challenger',top)]:
        cols=['ret','relative','win','lose','scored']+(['top5','target'] if who=='old' else [])
        s=s.merge(f[ID+cols].rename(columns={'ticker':who,**{i:who+'_'+i for i in cols}}),on=K+[who],validate='1:1')
    a=s[s.status=='ok']
    assert len(a)==52 and a.old_scored.all() and a.challenger_scored.all()
    assert np.allclose(a.gross,(a.challenger_ret-a.old_ret)*a.weight) and np.allclose(a.gross-a.cost,a.net)
    assert np.allclose(a.old_target,a.weight)
    s['reversal']=(-s.net).where(s.cancel,0.).where(s.status=='ok')
    write(s,'swap_outcomes')
    p=p.merge(s[K+['old','status','cancel','net']].rename(columns={'old':'ticker'}),on=ID,how='left',validate='1:1')
    p['swap']=p.status.eq('ok');p['cancelled']=p.swap&p.cancel.eq(True)
    p['opportunity']=~(p.status.notna()&~p.swap)
    for name in ['full','extended','base']:
        p[name+'_impact']=(-.5*p.weighted).where(p[name+'_chosen'],0.).where(p.scored)
    write(p,'results')
    write(p.loc[p.top5,ID+['target','ret','relative','weighted','full_chosen','extended_chosen','swap','cancelled','net']].sort_values(['market','weighted'],ascending=[True,False]),'best5')
    records=[]
    for m in M:
        x=p[(p.market==m)&p.scored]
        for rule,flag in dict(all=x.scored,ET89=x.full_chosen,others=~x.full_chosen,ET92=x.extended_chosen,saved=x.saved,
                ET83=x.swap,not_swapped=~x.swap&x.opportunity,cancel=x.cancelled,kept_swap=x.swap&~x.cancelled).items():
            f=x[flag];b=f[f.top5]
            swap=rule in ['ET83','cancel','kept_swap']
            delta=f.net if swap else -.5*f.weighted
            records.append(dict(market=m,rule=rule,n=len(f),win=f.win.sum(),lose=f.lose.sum(),positive=f.ret.gt(0).sum(),
                win_rate=f.win.mean(),lose_rate=f.lose.mean(),n_top=len(b),top_sum=b.weighted.sum(),
                target_gains=f.weighted.clip(lower=0).sum(),target_loss=f.weighted.clip(upper=0).sum(),
                positive_delta=delta.clip(lower=0).sum(),negative_delta=delta.clip(upper=0).sum(),total_delta=delta.sum()))
    write(records,'attribution')
    out=[]
    for m in M:
        b=a[a.market==m]
        for name,f in [('all',b),('cancel',b[b.cancel]),('kept',b[~b.cancel])]:
            out.append(dict(market=m,rule=name,n=len(f),wins=f.net.gt(0).sum(),net=f.net.sum(),old_win=f.old_win.sum(),
                new_win=f.challenger_win.sum(),old_lose=f.old_lose.sum(),new_lose=f.challenger_lose.sum(),
                surrendered=f[f.old_win.eq(True)&f.challenger_win.eq(False)].shape[0],
                adverse=f[f.old_win.eq(True)&f.net.lt(0)].shape[0],change_if_cancelled=-f.net.sum()))
    write(out,'swap_summary')
def modeltest(p,top):
    rows=[];months=[];pairs=[]
    for group,f in [('F7',p),('top10',top)]:
        for m in M:
            v=f[(f.market==m)&f.scored].copy()
            vs=[]
            for mod in METHODS:
                u=v['p_up_'+mod];d=v['p_down_'+mod]
                assert np.allclose(u+d,v.amplitude) and u.between(0,1).all() and d.between(0,1).all()
                w=v.win.astype(float);l=v.lose.astype(float);ex=w+l>0
                b=pd.DataFrame(dict(month=v.month,quintile=v.quintile,up=(w-u)**2,down=(l-d)**2,win=w,lose=l,
                                    pred_up=u,pred_down=d,clean=v.clean,D=v[mod],extreme=ex))
                b['sum2']=b.up+b.down
                b['hit']=((np.sign(b.D-.5)*(2*w-1)+1)/2).where(ex)
                b['direction']=((b.D-w)**2).where(ex)
                bydate=b.groupby('month').sum2.mean().rename(mod)
                vs.append(bydate)
                for sample,sub in [('all',b),('since24',b[b.month>='2024']),('no_fallback',b[b.clean])]+[('Q'+str(i),b[b.quintile==i]) for i in range(1,6)]:
                    cols=['up','down','sum2','hit','direction','pred_up','pred_down']
                    g=sub.groupby('month')[cols].mean()
                    rows.append(dict(group=group,market=m,model=mod,sample=sample,n=len(sub),months=len(g),win=sub.win.sum(),
                        lose=sub.lose.sum(),hits=sub.hit.sum(),n_ext=sub.extreme.sum(),hit_cases=sub.hit.mean(),
                        **g.mean().to_dict()))
                for key in ['quintile',['month','quintile']]:
                    hits=0.;n=0;cells=0
                    for _,s in b[b.extreme].groupby(key):
                        u=s.loc[s.win==1,'D'].to_numpy();d=s.loc[s.lose==1,'D'].to_numpy()
                        if not len(u)*len(d):continue
                        n+=len(u)*len(d);hits+=((np.sign(u[:,None]-d)+1)/2).sum();cells+=1
                    pairs.append(dict(group=group,market=m,model=mod,match='vol' if type(key)==str else 'vol_month',
                        cells=cells,n_pairs=n,hits=hits,accuracy=hits/n if n else np.nan))
            y=pd.concat(vs,axis=1).reset_index().assign(group=group,market=m)
            for mod in ['base','vol']:y['vs_'+mod]=y[mod]-y.extended
            months.append(y)
    write(rows,'scores');write(pairs,'pairs')
    x=pd.concat(months,ignore_index=True);write(x,'monthly')
    frame=x[x.group=='F7'].pivot(index='month',columns='market',values=['vs_base','vs_vol']).dropna()
    a=frame.to_numpy();n=len(a);assert n>=24
    intervals=[]
    for block in (6,3,12):
        rng=np.random.default_rng(20261212)
        i=((rng.integers(n,size=(12000,(n+block-1)//block,1))+np.arange(block))%n).reshape(12000,-1)[:,:n]
        boot=a[i].mean(1);mu=a.mean(0);sd=boot.std(0,ddof=1);ok=sd>1e-14
        assert ok.all()
        crit=np.quantile(np.abs((boot[:,ok]-mu[ok])/sd[ok]).max(1),.95)
        for j,(k,m) in enumerate(frame.columns):
            intervals.append(dict(block=block,market=m,reference=k,months=n,delta=mu[j],low=mu[j]-crit*sd[j],high=mu[j]+crit*sd[j],sd=sd[j],critical=crit))
    write(intervals,'bands')
def main():
    db,_=z.panel()
    clock=read('clock')
    assert (clock.last_price<clock.date).all() and (clock.latest_plan<clock.date).all() and (clock.latest_train<clock.cut).all()
    p=annotate(read('predictions'),db,clock)
    top=annotate(unpack('top10').assign(slot=-1),db,clock)
    pack(top[ID+['month','position','scored','median','ret','relative','win','lose','clean']],'label10')
    forensics(p,top)
    modeltest(p,top)
    print(read('attribution').query("rule in ['ET89','ET92','saved','ET83']")[['market','rule','n','win','lose','n_top','total_delta']].round(5).to_string())
if __name__=='__main__':main()
