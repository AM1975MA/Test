from esteso import *
from valida import read
def reports(g,market,mode):
    g=g.copy();S=[]
    g['absstep']=abs(g['last'])
    q=g.groupby('date')
    g['bin']=2*(g.quality>q.quality.transform('median')).astype(int)+(g.absstep>q.absstep.transform('median')).astype(int)+4*(g.direction>0).astype(int)
    g['hit']=(g.direction*g.D0*g.retM>0).where(g.retM.notna()).astype(float)
    g['fhit']=(g.direction*g.fixed*g.retM>0).where(g.retM.notna()).astype(float)
    g['ahit']=(g.direction*g.adaptive*g.retM>0).where(g.retM.notna()).astype(float)
    g['flip']=(g.Dprev*g.D0<0).astype(float);g['fflip']=(g.fixed*g.fixedprev<0).astype(float)
    g['always']=(g.retM>0).where(g.retM.notna()).astype(float)
    for k,p in [('still',0),('copy',g['last']),('atten',g.mu*g.stability)]:
        g[k]=np.degrees(abs(np.angle(np.exp(1j*(g.actual-p)))))
    g['stepgain']=g['still']-g['atten']
    g['magnitude']=np.degrees(g.absstep)
    def row(y,v,z,kind,metric,n,grp):
        nmon=len(y)
        lo=hi=np.nan
        if nmon>=24:
            boot=draws(nmon,6)@y.to_numpy()/nmon
            lo,hi=2*y.mean()-np.quantile(boot,[.975,.025])
        return dict(market=market,sample=mode,period=grp,kind=kind,metric=metric,months=nmon,n=n,base=v.mean(),new=z.mean(),diff=y.mean(),l95=lo,u95=hi)
    for grp,x in [('Tutte',g),('Prima2022',g[g.date<'2022']),('Dal2022',g[g.date>='2022'])]:
        if not len(x):continue
        for base,new in [('hit','fhit'),('hit','ahit'),('fhit','ahit'),('flip','fflip'),('copy','atten'),('still','atten'),('always','ahit')]:
            t=x.dropna(subset=[base,new]);u=t.groupby('date')[[base,new]].mean();v=u[base];z=u[new]
            S.append(row(z-v,v,z,'media',new+'-'+base,len(t),grp))
        if mode!='esteso':continue
        for key in ['stability','strength']:
            for match in [0,1]:
                cols=['date','bin'] if match else ['date']
                mask=x[key]>=x.groupby('date')[key].transform('median')
                for metrics in [['hit','fhit','ahit','always'],['copy','atten','still','stepgain','magnitude']]:
                    test=x[metrics[0]].notna()
                    t=x[test].assign(high=mask[test]);val=t.groupby(cols+['high'])[metrics].mean().unstack()
                    n=t.groupby(cols+['high']).size().unstack(fill_value=0)
                    ok=n.min(axis=1)>=2
                    val=val.loc[ok].groupby(level='date').mean()
                    for met in metrics:
                        v=val[met][False];z=val[met][True]
                        S.append(row(z-v,v,z,key+str(match),met,n[ok].sum().sum(),grp))
    return S
def main():
    rows=[];coverage=[];d=rose();com=pd.read_csv(D/'mesi.csv').month
    lab=read('esiti').query('h=="M"').reset_index(drop=True)
    stats=read('diagnosi_futura');orig=read('variabili')
    pair=[]
    for m in M:
        p=read('pannello_'+m)
        cl=['D0','fixed','adaptive','fixedprev','direction','stability','strength','quality','last','mu']
        g=p.dropna(subset=cl);x=g[g.retM.notna()]
        coverage.append(dict(market=m,n=len(p),signal=len(g),outcome=len(x),dates=x.date.nunique(),min=x.date.min(),max=x.date.max()))
        rows+=reports(g,m,'esteso')
        a=d[d.market==m];dt,nm,c,_,_=prezzi(m);i=dt.get_indexer(a.date);j=nm.get_indexer(a.ticker)
        W=np.diff(np.log(np.where(c>0,c,np.nan))[i[:,None]+np.arange(-111,0),j[:,None]],axis=1)
        z=adaptive(W)[0];z.index=a.index
        np.testing.assert_allclose(z.fixed,orig.loc[a.index,'dsmooth'],rtol=0,atol=2e-10,equal_nan=True)
        z['date']=a.date.dt.strftime('%Y-%m-%d');z['ticker']=a.ticker;z['slot']=a.slot;z['market']=m
        z['retM']=lab.loc[a.index,'ret'];z['actual']=stats.loc[a.index,'futureAngle']
        y=z[(a.position>0)&z.date.str[:7].isin(com)].dropna(subset=cl)
        rows+=reports(y,m,'dieci')
        for date,b in z[z.slot!=''].groupby('date'):
            if not (b.retM.notna().all() and (b.direction.prod(skipna=False)<0)):continue
            for key in ['D0','fixed','adaptive']:
                if b[key].prod(skipna=False)<0:
                    pr=np.sign(b.direction.iloc[0]*b[key].iloc[0]);r=b.retM.mean()
                    pair.append(dict(market=m,date=date,model=key,pred=pr,ret=r,correct=pr*r>0))
    save(pd.DataFrame(rows),'trasferimento.csv')
    save(pd.DataFrame(coverage),'copertura.csv')
    save(pd.DataFrame(pair),'confronti_coppia.csv')
    print(pd.DataFrame(coverage))
if __name__=='__main__':main()
