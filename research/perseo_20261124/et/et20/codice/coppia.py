from piani import *
def main():
    det=[];out=[]
    for m in M:
        raw=leggi(m).query('src=="T00" and slot==slot')
        for h in ['M','21']:
            for name in ['D','I','B','S','recent','soloV','Dc']:
                t=paired(split(raw,h),name)
                a=t.iloc[::2].reset_index(drop=True);b=t.iloc[1::2].reset_index(drop=True)
                f=np.sign(a[name]);g=np.sign(b[name])
                predA=a.direction*f;predB=b.direction*g
                x=pd.DataFrame(dict(market=m,h=h,signal=name,mo=a.mo,date=a.date,end=a.end if h=='M' else '',a=a.ticker,b=b.ticker,rA=a.r,rB=b.r,pA=predA,pB=predB,sA=f,sB=g,tA=a.direction,tB=b.direction,diff=f!=g,opposed=a.direction!=b.direction,cA=a['cont'],cB=b['cont']))
                x['raw']=(a.r+b.r)/2;x['actual']=np.sign(x.raw)
                x['comp']=(a['cont'].astype(int)-b['cont'].astype(int))*f
                x['common']=predA==predB
                x['signed']=np.where(x.common,predA*x.raw,np.nan)
                x['correct']=np.where(x.common,x.signed>0,np.nan)
                x['wins_rank']=np.where(~x.common,(a.r-b.r)*predA>0,np.nan)
                assert (x.common==(x['diff']==x.opposed)).all()
                det.append(x)
                for era,k in [('tutte',x),('prima',x[x.mo<'2022']),('dopo',x[x.mo>='2022'])]:
                    for (diff,opp),v in k.groupby(['diff','opposed']):
                        common=diff==opp
                        long=(v.pA>0); short=(v.pA<0)
                        out.append(dict(market=m,h=h,signal=name,era=era,diff=diff,opposed=opp,n=len(v),favor=(v.comp>0).sum() if diff else np.nan,against=(v.comp<0).sum() if diff else np.nan,ties=(v.comp==0).sum() if diff else np.nan,up=(v.raw>0).sum(),right=v.correct.sum() if common else np.nan,rank=v.wins_rank.sum() if not common else np.nan,
                            calls_up=long.sum() if common else np.nan,calls_down=short.sum() if common else np.nan,ok_up=(v.raw[long]>0).sum() if common else np.nan,ok_down=(v.raw[short]<0).sum() if common else np.nan,rate_up=v.raw[long].mean() if common else np.nan,rate_down=v.raw[short].mean() if common else np.nan,rel=v.signed.mean() if common else np.nan))
    tab=pd.DataFrame(out);save(tab,'coppia.csv');save(pd.concat(det,ignore_index=True),'coppia_dettaglio.csv')
    print(tab.query("signal=='D' and h=='M' and (diff==True or opposed==False and era=='tutte')").round(4).to_string(index=False))
if __name__=='__main__':main()
