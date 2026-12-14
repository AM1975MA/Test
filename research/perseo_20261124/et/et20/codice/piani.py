from prepara import *
PRIMARY=['D','I','B','S']
CHECKS=['Dc','T','recent','ampV','ampR','soloV','soloR','amplitude','B_eq','B_direct','B_10','B_21','B_42','S_direct','S_eq','Bc','Sc','B_T','S_T']
def leggi(m):
    return pd.read_csv(O/('misure_'+m+'.csv.gz'),low_memory=False,float_precision='round_trip')
def read(file):
    return pd.read_csv(O/(file+'.csv'),float_precision='round_trip',dtype={'h':str})
@lru_cache(maxsize=8)
def boot(n,b):
    rnd=np.random.default_rng(20261214)
    v=rnd.integers(n,size=(12000,(n+b-1)//b))
    ix=((v[:,:,None]+np.arange(b))%n).reshape(12000,-1)[:,:n]
    return np.bincount((ix+np.arange(12000)[:,None]*n).ravel(),minlength=n*12000).reshape(-1,n).astype(float)
def split(g,h):
    t=g.copy()
    t['r']=t['ret'+h]
    t['direction']=np.sign(t.trend)
    t['rh']=t.direction*np.log1p(t.r)/(t.length if h=='M' else int(h))
    t['cont']=t.rh>0;t['up']=t.r>0;t['rev']=t.rh<0
    t['brake']=t['cont']&(t.rh<abs(t.trend))
    t['strong']=t.intensity>=1
    t['with3']=t.recent>0
    t['signedret']=t.direction*t.r
    return t[np.isfinite(t.r)&(t.n21>=17)&(abs(t.trend)>1.e-12)&np.isfinite(t.recent)].copy()
def delta(a,pos):
    if not pos.any() or pos.all():return np.nan
    return a[pos].mean()-a[~pos].mean()
def pair(g,name,ci0=True):
    # vettori ordinati per mese e slot
    p=g[name].to_numpy()>0; y=g['cont'].to_numpy()
    a=g.direction.to_numpy()>0
    d=delta(y,p)
    z=np.where(p,g.direction,-g.direction)
    hit=z*g.r.to_numpy()>0
    res=dict(n=len(g),months=len(g)//2,npos=p.sum(),nneg=(~p).sum(),plus=y[p].sum(),minus=y[~p].sum(),delta=d,hit=hit.sum(),always=g.up.sum(),trend=y.sum(),drop=(g.r<0).sum(),lost=(z*g.r.to_numpy()<0).sum(),fp=((z<0)&(g.r>0)).sum(),found=((z<0)&(g.r<0)).sum(),braking=delta(g.brake.to_numpy(),~p),dp=delta(y[a],p[a]),dn=delta(y[~a],p[~a]),ntpos=a.sum(),phase_pos=a[p].mean() if p.any() else np.nan,phase_neg=a[~p].mean() if not p.all() else np.nan)
    res['standard']=a.mean()*res['dp']+(1-a.mean())*res['dn']
    jj=p.reshape(-1,2); yy=y.astype(float).reshape(-1,2)
    sub=jj[:,0]!=jj[:,1];diff=np.where(jj[:,0],1,-1)*(yy[:,0]-yy[:,1])
    res.update(split=sub.sum(),favor=(sub&(diff>0)).sum(),against=(sub&(diff<0)).sum())
    if ci0 and len(g)>=48:
        r=boot(len(g)//2,6)
        num=r@((jj*yy).sum(1));den=r@jj.sum(1)
        with np.errstate(divide='ignore',invalid='ignore'):
            v=num/den-(r@yy.sum(1)-num)/(len(g)-den)
        if np.isfinite(v).all():res.update(zip(['lo','hi'],np.quantile(v,[.025,.975])))
    return res
def econ(g,name):
    ax=np.sign(g.trend.to_numpy())
    z=ax if name=='Trend' else ax*np.sign(g[name].to_numpy())
    active=z[0::2]!=z[1::2]
    w=active*z[0::2]*.10
    gross=w*(g.r.to_numpy()[0::2]-g.r.to_numpy()[1::2])
    delay=w*(g.late.to_numpy()[0::2]-g.late.to_numpy()[1::2])
    delay=np.where(active,delay,0.)
    a=g.iloc[::2];b=g.iloc[1::2]
    tab=pd.DataFrame(dict(mo=a.mo,date=a.date,end=a.end,tickerA=a.ticker,tickerB=b.ticker.to_numpy(),retA=a.r,retB=b.r.to_numpy(),w=w,event=active,gross=gross,net=gross-.0006*active,stress=gross-.0012*active,late=delay-.0006*active))
    s=tab.net
    t=dict(n=len(tab),events=active.sum(),pos=(s>0).sum(),wins=(gross>0).sum(),gross=gross.mean(),net=s.mean(),stress=tab.stress.mean(),delay=tab.late.mean(),delay_n=tab.late.notna().sum(),trim=(s.sum()-s.max())/(len(s)-1),worst=s.min(),best=s.max())
    if len(tab)>=24:
        z=boot(len(tab),6)@s/len(tab);t.update(zip(['lo','hi'],np.quantile(z,[.025,.975])))
    return t,tab
def paired(g,key):
    t=g[np.isfinite(g[key])&(abs(g[key])>1.e-12)].copy()
    a=t[t.groupby('mo').mo.transform('size')==2].sort_values(['mo','slot'])
    assert (a.slot.to_numpy()[::2]=='A').all() and (a.slot.to_numpy()[1::2]=='B').all()
    return a
def main():
    out=[];perf=[];mo=[];cross=[];annual=[]
    ref=pd.read_csv(D/'conteggi.csv',dtype={'h':str})
    mask=pd.read_csv(D/'campioni19.csv',dtype={'h':str}).query('scope=="Piano" and h=="M" and match')
    for m in M:
        raw=leggi(m).query('src=="T00" and slot==slot')
        use=mask[mask.market==m].mo
        for h in ['M','21','5','10']:
            g=split(raw,h)
            for tag,x in [('ET19',g[g.mo.isin(use)]),('prima',g[g.mo<'2022']),('dopo',g[g.mo>='2022']),('tutte',g),('completo',g[g.same86]),('origine',g[g.archive_fallback==False])]:
                for name in PRIMARY+['Dc','recent','soloV','B_direct','S_direct','Bc','Sc']:
                    t=paired(x,name)
                    if len(t)<4:continue
                    p=pair(t,name)
                    out.append(dict(market=m,h=h,sample=tag,signal=name,**p))
                    if tag=='ET19' and name=='D':
                        row=ref[(ref.market==m)&(ref.h==h)&(ref.model=='exp7_D_pura')].iloc[0]
                        for f in ['hit','n','always','trend','drop','plus','minus','npos','nneg','fp','found']:
                            expected=row[dict(plus='plus_cont',minus='minus_cont',npos='nplus',nneg='nminus',fp='false_alarm',found='correct_drop').get(f,f)]
                            assert p[f]==expected,(m,h,f,p[f],expected)
                        cross.append(dict(market=m,h=h,n=len(t),match=True))
                    if h=='M':
                        if tag=='tutte':
                            for y,u in t.groupby(t.mo.str[:4]):
                                annual.append(dict(market=m,year=y,signal=name,**pair(u,name,False)))
                        for sig in [name,'Trend']:
                            res,tab=econ(t,sig)
                            perf.append(dict(market=m,sample=tag,signal=name,rule=sig,**res))
                            if tag=='tutte':mo.append(tab.assign(market=m,signal=name,rule=sig))
    for k,data in [('piani',out),('inclinazione',perf),('verifica19',cross),('annuale',annual)]:save(pd.DataFrame(data),k+'.csv')
    save(pd.concat(mo,ignore_index=True),'episodi.csv')
    print(pd.DataFrame(out).query("signal=='D' and h=='M' and sample in ['ET19','prima','dopo','tutte']")[['market','sample','months','npos','plus','nneg','minus','delta','standard','hit','trend','always']].round(4).to_string(index=False))
    print(pd.DataFrame(perf).query("signal==rule and sample=='tutte' and signal in ['D','I','B','S']").round(5).to_string(index=False))
if __name__=='__main__':main()
