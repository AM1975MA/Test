"""Adjacent pair tests. Positive gains favour the first method. Aggregate by date before inference."""
from percorso import *
PREF={'Regolare':'quality','BassaVol':'vol21','TotoStretto':'large_width','Efficienza':'eff21'}
NAMES=['Prezzo',*ROUTES,'Stabile']
TEST=[('Percorso','Prezzo'),('Toto','Percorso'),('EstesoP','Esteso'),('Stabile','Prezzo')]
MORE=[('Ordine','Prezzo'),('P21','Prezzo'),('P63','Prezzo')]
KEY=['market','date','pos']

def dd_open(g,field,d2):
    out=pd.Series(np.nan,index=g.index)
    for m,t in g.groupby('market'):
        a=hf.rettifiche.carica(m,base=not d2)
        days=pd.DatetimeIndex(a['dates'])
        names=pd.Index(a['names'])
        px=a['open']
        for r in t.itertuples():
            stop=getattr(r,field)
            if pd.isna(stop):continue
            u,v=days.get_loc(r.date),days.get_loc(stop)
            path=px[u:v+1,names.get_loc(r.ticker)]
            if (np.isfinite(path)&(path>0)).all():
                out.at[r.Index]=1-(path/np.maximum.accumulate(path)).min()
    return out

def pairs(z,tag):
    field,valid,end={'base':('y','valid','end'),'month':('month','valid_month','month_end'),
        'd2':('d2','valid_d2','end'),'since23':('y','valid','end')}[tag]
    t=z[z[valid]&z.in10].copy().sort_values(K+['position']).reset_index(drop=True)
    t=t.loc[t.date.ge('2023-01-01' if tag=='since23' else '2022-01-01')].copy()
    t['dd']=dd_open(t,end,tag=='d2')
    t['ret']=t[field]
    t['down']=(-t.ret).clip(lower=0)
    assert t.groupby(K).size().eq(10).all() and t.ret.notna().all()
    t['month']=t.date.dt.strftime('%Y-%m')
    t['common']=t.groupby('month').market.transform('nunique')==3
    x=t[t.position<10].reset_index(drop=True)
    y=t[t.position>1].reset_index(drop=True)
    assert x[K].equals(y[K]) and (y.position-x.position).eq(1).all()
    dates=x[K+['month','common']].copy()
    dates['pos']=x.position.astype(int)
    dates['row_a']=x.row
    dates['row_b']=y.row
    dates['support']=tag
    dates['comparable']=(abs(x.ret21-y.ret21)<=.25*(x.vol21+y.vol21)*np.sqrt(21))&(
                      np.maximum(x.vol21,y.vol21)<=1.25*np.minimum(x.vol21,y.vol21))
    dates['disjoint']=dates.pos%2==1
    diff=x.ret-y.ret
    loss=x.down-y.down
    def sign(a):return np.sign(np.where(abs(a)<=1.e-12,0.,a))
    def hit(dir):return .5+.5*dir*sign(diff)
    mv={'delta':diff,'loss':loss,'dd':x.dd-y.dd,'ORIG_hit':hit(1)}
    for arm,k in PREF.items():
        direction=sign(x[k]-y[k])*(-1 if k in ['vol21','large_width'] else 1)
        mv[arm+'_side']=direction
        mv[arm+'_hit']=hit(direction)
        mv[arm+'_gain']=direction*diff
        mv[arm+'_vs_rank']=(direction-1)*diff/2
        mv[arm+'_avoid']=-direction*loss
        mv[arm+'_avoiddd']=-direction*(x.dd-y.dd)
    for arm in NAMES:
        d=x[arm]-y[arm]
        mv[arm+'_pred']=d
        mv[arm+'_hit']=hit(sign(d))
        mv[arm+'_mse']=(diff-d)**2
        if arm!='Stabile':
            est=x['L_'+arm]-y['L_'+arm]
            mv[arm+'_loss']=(loss-est)**2
    raw=pd.concat([dates,pd.DataFrame(mv)],axis=1)
    gain=dict(pair=mv['Regolare_gain'],vs_rank=mv['Regolare_vs_rank'])
    for a,b in TEST:
        gain['mse_'+a]=mv[b+'_mse']-mv[a+'_mse']
        if a in ('Toto','Percorso'):gain['loss_'+a]=mv[b+'_loss']-mv[a+'_loss']
        if a!='EstesoP':gain['hit_'+a]=mv[a+'_hit']-mv[b+'_hit']
    assert len(gain)==11
    d=pd.concat([dates,pd.DataFrame(gain)],axis=1)
    return t,raw,d,list(gain)

def infer(d,cols,tag):
    grid=pd.period_range('2023-01' if tag=='since23' else '2022-01','2026-10',freq='M').astype(str)
    mat=d.groupby(['month','market'])[cols].mean().unstack().reindex(grid)
    mat.columns.names=['metric','market']
    assert len(mat.columns)==33
    common=mat.dropna()
    rows=[]
    for block in (6,3,12):
        b=common_bands(mat,block).reset_index().assign(support=tag)
        for k in (1,3):
            b['omit'+str(k)]=[np.sort(common[r.metric,r.market])[:-k].mean() for r in b.itertuples()]
        rows.append(b)
    return pd.concat(rows,ignore_index=True)

def direct(raw,tag):
    rows=[]
    for m,z in raw.groupby('market'):
        for sample,g in [('own',z),('common',z[z.common]),('comparable',z[z.common&z.comparable]),
                         ('disjoint',z[z.common&z.disjoint])]:
            for arm in PREF:
                a=g.filter(regex='^'+arm+'_').copy()
                a.columns=a.columns.str[len(arm)+1:]
                a['rank_hit']=g.ORIG_hit
                a['side_change']=(a.side<0).astype(float)
                a['equal_rank_side']=(a.side==0).astype(float)
                a['dd_change']=(1-a.side)*g.dd/2
                grouped=a.groupby(g.date).mean()
                rows.append(dict(market=m,support=tag,sample=sample,arm=arm,n=len(a),months=len(grouped),
                     n_dd=a.avoiddd.count(),months_dd=grouped.avoiddd.count(),ties=(a.side==0).sum(),
                     n_win=(a.hit==1).sum(),n_loss=(a.hit==0).sum(),median=grouped.gain.median(),
                     wins_month=(grouped.gain>0).sum(),**grouped.mean().to_dict()))
    return rows

def compare(raw,tag):
    rows=[]
    for m,z in raw.groupby('market'):
        for sample,g in [('own',z),('common',z[z.common]),('comparable',z[z.common&z.comparable]),
                         ('disjoint',z[z.common&z.disjoint])]:
            for a,b in TEST+MORE:
                for kind in ['mse','loss','hit']:
                    if a=='Stabile' and kind=='loss':continue
                    ab=g.groupby('date')[[a+'_'+kind,b+'_'+kind]].mean()
                    v,r=ab.mean()
                    gain=(v-r) if kind=='hit' else r-v
                    change=g[a+'_hit']!=g[b+'_hit']
                    rows.append(dict(market=m,support=tag,sample=sample,arm=a,ref=b,metric=kind,n=len(g),months=len(ab),
                        value=v,control=r,gain=gain,pct=100*gain/r if r and kind!='hit' else np.nan,
                        changed=change.sum(),won=(g[a+'_hit']>g[b+'_hit']).sum(),lost=(g[a+'_hit']<g[b+'_hit']).sum()))
    return rows

def whole(t,tag):
    rows=[]
    t=t.copy()
    t['ORIG']=-t.position
    t['Regolare']=t.quality
    def demean(a):return a-a.groupby([t.market,t.date]).transform('mean')
    ry=demean(t.ret)
    order=demean(t.groupby(K).ret.rank())
    for arm in NAMES+['ORIG','Regolare']:
        pred=demean(t.groupby(K)[arm].rank())
        den=np.sqrt((pred**2).groupby([t.market,t.date]).sum()*(order**2).groupby([t.market,t.date]).sum())
        corr=(pred*order).groupby([t.market,t.date]).sum()/den
        score=pd.DataFrame(dict(spearman=corr))
        score['common']=t.groupby(K).common.first()
        if arm in NAMES:
            score['mse']=((ry-demean(t[arm]))**2).groupby([t.market,t.date]).mean()
        for m,g in score.groupby(level='market'):
            for sample,z in [('own',g),('common',g[g.common])]:
                rows.append(dict(market=m,support=tag,sample=sample,arm=arm,n=len(z),spearman=z.spearman.mean(),
                       valid_rank=z.spearman.count(),mse=z.mse.mean() if 'mse' in z else np.nan))
    return rows

def main():
    z=pd.read_pickle('tmp/studio.pkl').merge(pd.read_pickle('tmp/titoli.pkl'),on=H+['row'],validate='1:1')
    b=[];out=[];ab=[];all_top=[];details=[];daily=[]
    for tag in ['base','since23','month','d2']:
        t,p,d,cols=pairs(z,tag)
        details.append(p)
        daily.append(d.groupby(K+['month','support','common'],as_index=False)[cols].mean())
        b.append(infer(d,cols,tag))
        out.extend(direct(p,tag))
        ab.extend(compare(p,tag))
        all_top.extend(whole(t,tag))
    bands=pd.concat(b,ignore_index=True)
    primary=bands.query('support=="base" and block==6')
    assert len(primary)==33 and primary.n.eq(51).all()
    save(primary,'principale',False)
    save(bands,'bande',False)
    save(pd.DataFrame(out),'spareggio',False)
    save(pd.DataFrame(ab),'confronti',False)
    save(pd.DataFrame(all_top),'graduatoria',False)
    save(pd.concat(daily,ignore_index=True),'mesi')
    raw=pd.concat(details,ignore_index=True)
    for m in M:compact(raw[raw.market.eq(m)],'coppie_'+m)
    print(primary.pivot(index='metric',columns='market',values='estimate').to_string())
    print(primary[(primary.lo>0)|(primary.hi<0)])
if __name__=='__main__':main()
