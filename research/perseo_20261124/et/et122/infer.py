from lock import *
months=pd.period_range('2022-01','2026-10',freq='M').astype(str)
def draw():
    for k in [6,3,12]:
        rng=np.random.default_rng(20261212)
        i=(rng.integers(0,58,(12000,(57+k)//k,1))+np.arange(k)).reshape(12000,-1)[:,:58]%58
        yield k,np.apply_along_axis(lambda v:np.bincount(v,minlength=58),1,i)
def inference(frame,keys,family,rows):
    data=frame.copy();data['month']=data.date.str[:7]
    a=data.pivot(index='month',columns='market',values=keys).reindex(months)
    x=a.values;avg=np.nanmean(x,0);count=np.isfinite(x).sum(0)
    for k,w in draw():
        denom=w@np.isfinite(x).astype(float)
        est=(w@np.nan_to_num(x))/np.where(denom>0,denom,np.nan)
        sd=np.nanstd(est,0,ddof=1);use=(count>=24)&(sd>1.e-12)
        dev=(est[:,use]-avg[use])/sd[use]
        z=np.quantile(np.nanmax(abs(dev),axis=1),.95)
        for j,(key,m) in enumerate(a.columns):
            d=sd[j]*z if use[j] else np.nan
            rows.append(dict(family=family,market=m,metric=key,block=k,n=count[j],mean=avg[j],lo=avg[j]-d,hi=avg[j]+d,
                post24=np.nanmean(x[24:,j]),n24=np.isfinite(x[24:,j]).sum(),critical=z))
def interaction(a,name,rows):
    a=a.dropna(subset=rules).copy()
    a['P']=a.NP-a.OP;a['S']=a.NS-a.OS;a['I']=a.S-a.P
    inference(a.reset_index(),['P','S','I'],name,rows)
    return a
def main():
    rows=[];p=get('paired').query('scope=="all" and case=="main"')
    b=get('local').query('scope=="all"').merge(p[K+['O','N']],how='left',on=K)
    b['old']=b.O-.5;b['new']=b.N-.5;b['gain']=b.N-b.O;b['bo']=b.bO-b.bN;b['bv']=b.bV-b.bN
    inference(b,['old','new','gain','bo','bv'],'signal',rows)
    top=get('top').query('full')
    a=interaction(top.pivot(index=K,columns='rule',values='net')[rules],'selection',rows)
    put(a.reset_index(),'common')
    g=get('months')
    a=g.pivot(index=['market','month'],columns='key',values='log')
    v=a[[k+'_base' for k in rules]].copy();v.columns=rules;v.index.names=K
    interaction(v*1200,'account',rows)
    put(rows,'intervals')
    acc=get('accounts');out=[]
    for r in acc.itertuples():
        x=a.loc[r.market];diff=x[r.key]-x['UNICA_'+r.scenario]
        omit=diff.sort_values().iloc[:-3]
        out.append(dict(market=r.market,key=r.key,active=diff.std()*np.sqrt(12),omit3=1200*omit.mean(),change=1200*diff.mean(),positive=(diff>1.e-12).sum()))
    put(acc.merge(pd.DataFrame(out),on=['market','key']),'stress')
    tar=read(96,'targets.csv').query('scope=="native" and valid and date>="2022"')
    quote=read(96,'predictions.csv')[K+['side','cost']]
    plans=get('plans').query('allowed').drop(columns='side')
    t=plans.melt(id_vars=K,value_vars=rules,var_name='rule',value_name='side')
    c=t.merge(tar,on=K+['side'],validate='m:1').merge(quote,on=K+['side'],validate='m:1')
    assert len(c)==165*4
    c['mae']=abs(c.cost-c.fee);c['win']=c.net>0
    put(c,'isolated')
    ex=get('execution');u=ex[ex.rule=='UNICA'].set_index(K)
    for k in ['real1','real2','plan1','plan2']:ex['d'+k]=ex[k]-ex.set_index(K).index.map(u[k]).values
    ex['achieved']=ex.choice*(ex.dreal1-ex.dreal2)/2
    ex['intended']=ex.choice*(ex.dplan1-ex.dplan2)/2
    put(ex,'delivery')
    assert len(get('controls'))==24 and len(acc)==72 and acc.error.max()<1e-7
if __name__=='__main__':main()
