"""Perseo KR. No fit or hyperparameter search. All tests are retrospective."""
import os,sys
import numpy as np,pandas as pd
from scipy.stats import rankdata,ttest_1samp
from inputs import hs,areas,bars,x6
models=['Kronos','Chronos','TimesFM']
targets=['segno','IC','aggiunta','rischio']
def rank(z):
    x=rankdata(z,axis=-1);return x-x.mean(-1,keepdims=True)
def corr(x,y):
    a=rank(x);b=rank(y)
    d=np.sqrt((a*a).sum(-1)*(b*b).sum(-1))
    # No signal for a completely tied ranking.
    return np.divide((a*b).sum(-1),d,where=d>0,out=np.zeros_like(d))
def core(pred,risk,y,cont,vol):
    pos=np.broadcast_to(y>0,pred.shape); neg=np.broadcast_to(y<0,pred.shape)
    hit=(1+np.sign(y)*np.sign(pred))/2
    ic=corr(pred,y)
    delta=corr(rank(pred)+rank(cont),y)-corr(cont,y)
    gain=corr(risk,abs(y))-corr(vol,abs(y))
    return np.stack([(hit*pos).sum(-1),(hit*neg).sum(-1),pos.sum(-1),neg.sum(-1),ic,delta,gain],axis=-1)
def combine(s):
    return np.stack([.5*(s[...,0]/s[...,2]+s[...,1]/s[...,3])-0.5,*[s[...,i] for i in [4,5,6]]],axis=-1)
def nulltest():
    g=np.random.default_rng(20270101)
    runs=[]
    for rep in range(128):
        r=g.normal(0,.01,(3,660,20))
        x=np.cumsum(r,axis=1)
        ix=np.arange(21,620,5)
        for h in hs:
            y=np.expm1(x[:,ix+h+1]-x[:,ix+1])
            mom=x[:,ix]-x[:,ix-21]
            cont=g.normal(size=y.shape);vol=g.uniform(size=y.shape)
            q=combine(core(mom,np.abs(mom),y,cont,vol).mean(1))
            for m,one in zip(areas,q):
                runs.append([rep,m,h,*one])
    a=pd.DataFrame(runs,columns=['rep','area','H',*targets])
    a.to_csv('private/rumore.csv',index=False)
    res=[]
    for (m,h),v in a.groupby(['area','H']):
        for t in targets:res.append((m,h,t,v[t].mean(),ttest_1samp(v[t],0).pvalue))
    v=pd.DataFrame(res,columns=['area','H','test','media','p']).sort_values('p')
    v['p_Holm']=np.maximum.accumulate(v.p.values*np.arange(len(v),0,-1)).clip(0,1)
    v.to_csv('out/rumore.csv',index=False)
    assert v.p_Holm.min()>.05
    # Invariant examples. Perfect, inverted and all tied.
    y=np.array([-2.,-1.,1.,3.])
    for s in [1,-1,0]:
        p=combine(core(y*s,abs(y),y,y[::-1],abs(y)))
        np.testing.assert_allclose(p[[0,1,3]],[s/2,s,0])
    print(v.head(3))
def targets_frame():
    assert pd.read_csv('out/rumore.csv').p_Holm.min()>.05
    a=pd.read_parquet('private/index.parquet')
    aud=[];parts=[]
    for m in areas:
        days,names,o,hi,lo,c,v,d=bars(m)
        u=a[a.area==m].copy()
        t=u.t.values;j=u.j.values.astype(int)
        assert np.array_equal(days[t],u.data) and np.array_equal(names[j],u.ticker)
        # Reconstruct the X6 input only from the prefix through t-21.
        past=t[:,None]+np.arange(-251,-20)
        dif=(c[past,j[:,None]]+d[past,j[:,None]])/c[past-1,j[:,None]]-1
        recon=np.nanmean(np.sign(dif),axis=1)
        np.testing.assert_allclose(recon,u.continuita.to_numpy(),atol=1.e-10)
        cash=d.cumsum(0)
        for h in hs:
            z=u.copy();z['H']=h
            start=t+1;end=start+h;ok=end<len(days);end=np.minimum(end,len(days)-1)
            y=(o[end,j]+(cash[end,j]-cash[start,j]))/o[start,j]-1
            y[(~ok)|(o[start,j]<=0)|(o[end,j]<=0)]=np.nan
            z['y']=y;z['entrata']=days[start];z['uscita']=pd.Series(days[end]).where(ok).values
            z['matura']=ok
            z['misura']=z.groupby('data').y.transform(lambda x:np.isfinite(x).all())
            # Direct cross-check of all forward openings and eligible dividends.
            cash2=sum(d[np.minimum(start+n,len(days)-1),j] for n in range(1,h+1))
            subset=np.isfinite(y)
            alt=(o[end,j]-o[start,j]+cash2)/o[start,j]
            err=np.max(abs(alt[subset]-y[subset]));assert err<1.e-10
            err6=np.nan
            if h in (5,21):
                old=x6(m,h,['data','j','y']).set_index(['data','j']).y.reindex(pd.MultiIndex.from_frame(z[['data','j']])).values
                print(m,h,"discrepanze",np.sum(np.isnan(y)!=np.isnan(old)),"errore",np.nanmax(abs(y-old)),flush=True)
                print(z.loc[np.isnan(y)!=np.isnan(old),["data","ticker","entrata","uscita","y"]].head(6),flush=True)
                np.testing.assert_allclose(y,old,equal_nan=True,atol=1e-10)
                err6=np.nanmax(abs(y-old))
            aud.append([m,h,len(z),z.data.nunique(),z[ok].data.nunique(),z[z.misura].data.nunique(),z.misura.sum(),z.loc[z.misura,'uscita'].max(),err,err6])
            parts.append(z.reset_index(names='id'))
    aa=pd.DataFrame(aud,columns=['area','H','coppie','date','mature','usate','etichette','fine','errore','errore_X6'])
    aa.to_csv('out/controlli.csv',index=False)
    df=pd.concat(parts,ignore_index=True);df.to_parquet('private/target.parquet')
    print(aa.to_string(index=False))
if __name__=='__main__':
    if 'null' in sys.argv:nulltest()
    if 'target' in sys.argv:targets_frame()
