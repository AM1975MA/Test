"""Copertura prevista da CONTROLLO.md e sensibilità numerica dopo il deposito."""
import numpy as np,pandas as pd
from scipy.stats import rankdata
out=[];tie=[];events=[]
for m in ['TR','USA','EU']:
    q=dict(np.load('privP/'+m+'_data.npz'))
    r=np.load('priv2/'+m+'.npz');x=r['X'];t=x[:,-1].astype(int)
    a=np.load('priv4/'+m+'.npz');p=a['prev']
    y=np.load('priv3/y'+m+'.npy');ex=np.isfinite(y)&(np.abs(y)>=.03)
    b=np.load('privP/'+m+'.npz');L=list(b['labels']);z=b['calls'];u=b['score'];f=b['features'][q['ptr'][21]:]
    S=z[:,0];D=z[:,9];clean=np.zeros(len(y),bool);T=D.copy()
    for j,d in enumerate(q['cut'][21:]):
        ix=np.flatnonzero(t==j)
        rr=np.diff(np.log(q['c'][d-181:d,x[ix,1].astype(int)]),axis=0)
        fit=np.isfinite(rr[:120]).sum(0)>=100
        fit[fit]=np.std(np.ma.masked_invalid(rr[:120,fit]),axis=0).filled(0)>1e-8
        clean[ix]=fit&(np.isfinite(rr[120:]).sum(0)>=55)
        for k in range(4):
            _,first,inv=np.unique(f[ix,k],axis=0,return_index=True,return_inverse=True)
            v=u[ix,k+3];raw=v[first[inv]]
            avg=np.sign(raw)*(rankdata(abs(raw))-.5)/len(ix)
            fix=np.where(2*u[ix,0]+avg>=0,1,-1)
            if k==2:T[ix]=fix
            tie.append(dict(m=m,date=r['dates'][j],method=L[7+k],repeated=len(ix)-len(first),score_diff=(raw!=v).sum(),
                           max_error=np.max(np.abs(raw-v)),sign_diff=(fix!=z[ix,k+7]).sum()))
    for g in ['A2_dec','cat']:
        sel=r['bits'][-1]&(1<<list(r['groups']).index(g))!=0
        for scope,keep in [('clean',sel&clean),('other',sel&~clean),('all',sel)]:
            use=keep&ex;ii=np.flatnonzero(use)
            jj=np.flatnonzero(use&(p>=0)&use[p]);prev=p[jj]
            stable=np.sign(y[jj])==np.sign(y[prev])
            def frac(v,b):return 100*v[b].mean() if b.sum() else np.nan
            def ba(pred):
                h=pd.DataFrame(dict(date=t[ii],family=x[ii,2],positive=y[ii]>0,correct=pred[ii]*y[ii]>0))
                if h.positive.nunique()<2:return np.nan
                w=1/h.groupby(['date','family']).date.transform('size')
                h['weight']=w/w.groupby(h.date).transform('sum')
                return 50*sum((g.weight*g.correct).sum()/g.weight.sum() for _,g in h.groupby('positive'))
            for tag,v in [('S',S),('G',z[:,5]),('SG',D),('fallback',np.where(clean,D,S)),('tie',T)]:
                if tag in ['fallback','tie'] and scope!='all':continue
                ok=v[jj]*y[jj]>0;before=v[prev]*y[prev]>0
                out.append(dict(m=m,g=g,scope=scope,method=tag,n=keep.sum(),ext=use.sum(),pairs=len(jj),BA=ba(v),
                      H=frac(before&~ok,stable),E=frac(before&ok,~stable),changes_vs_SG=(keep&(D!=v)).sum(),ext_changes_vs_SG=(use&(D!=v)).sum()))
            if scope=='all':
                for tag,v in [('SG',D),('G',z[:,5]),('SI',z[:,7]),('SX',z[:,11])]:
                    for side,take in [('up',use&(y>0)),('down',use&(y<0))]:
                        events.append(dict(m=m,g=g,method=tag,side=side,n=take.sum(),improved=(take&(v*y>0)&(S*y<0)).sum(),worse=(take&(v*y<0)&(S*y>0)).sum()))
df=pd.DataFrame(out)
base=pd.read_csv('p1/summary.csv')
both=df[df.scope=='all'].merge(base,on=['m','g','method'])
for k in ['BA','H','E']:np.testing.assert_allclose(both[k+'_x'],both[k+'_y'],atol=1.e-7,equal_nan=True)
df.to_csv('p1/coverage.csv',index=False,float_format='%.10g')
pd.DataFrame(tie).to_csv('p1/ties.csv',index=False,float_format='%.10g')
pd.DataFrame(events).to_csv('p1/switch.csv',index=False)
print('COVERAGE_OK')
