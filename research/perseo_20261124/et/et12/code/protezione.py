from estensione import *
def main():
    episodes=pd.read_csv(R/'episodi.csv',float_precision='round_trip')
    out=[]
    for m in MARKETS:
        b,a=paths('D2',m,0)
        free=proposal('D2',m,'Senza')
        for ref in ('UNICA','F8'):
            x=scenario('D2',m,ref,'base')
            for z in episodes.query('market==@m and scenario=="base" and reference==@ref').itertuples():
                k=z.k;e=k+z.days;plan=x.c.days.get_loc(z.next_plan)
                def counter(t):
                    w=b.copy();w[k:e]=t[k:e]
                    y=x if np.array_equal(w,b) else scenario('D2',m,ref,'base',custom=w)
                    assert max(abs(y.nav[:k+1]-x.nav[:k+1]))<1e-7
                    return y
                y=counter(a);omit=counter(free)
                def measures(o):
                    r=o.nav[k:]/x.nav[k]-1.
                    return np.array([r[:6].min(),r[5],r[plan-k],r[e-k]])
                h=measures(x);j=measures(y);u=measures(omit)
                np.testing.assert_allclose(h-u,[z.trail_low_5,z.trail_nav_5,z.trail_nav_plan,z.trail_nav_end],atol=1.e-10,rtol=0.)
                data=dict(market=m,reference=ref,ticker=z.ticker,review=z.review,sold=z.sold,error=max(x.err,y.err,omit.err))
                for name,val in [('standard',h-u),('extra',j-u),('change',j-h)]:
                    for col,value in zip(['low_5','nav_5','nav_plan','nav_end'],val):data[name+'_'+col]=value
                out.append(data)
    df=pd.DataFrame(out)
    assert len(df)==24
    save(df,'protezione.csv')
    print(df.groupby('reference').mean(numeric_only=True).T)
if __name__=='__main__':main()
