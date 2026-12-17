"""Independent vectorized win vs loss calculation and exploratory concentration diagnostics."""
from lock import *
import hashlib
def main():
    a=data122().merge(f.unpack('outcome_'),on=ID,validate='1:1')
    assert len(a)==120814 and a.ok.sum()==84278 and (a.valid&a.ok).sum()==78540
    ref=get('paired').query('case=="main" and scope=="all"').set_index(K)
    pre=get('pairs').query('case=="main"').set_index(K)
    allpairs=[];cov=[]
    for key,d in a.groupby(K,sort=False):
        b=d[d.ok]
        i,j,_=matches(b)
        assert hashlib.sha256(np.c_[i,j].astype('<i4').tobytes()).hexdigest()==pre.loc[key,'sha256']
        if not d.complete.iloc[0]:continue
        hi=b[b.up];lo=b[b.dn]
        sig1=np.exp(hi.lv.values[:,None]);sig2=np.exp(lo.lv.values)
        same=(hi.family_id.values[:,None]==lo.family_id.values)
        u,v=np.where((np.maximum(sig1,sig2)<=1.05*np.minimum(sig1,sig2))&~same&(abs(hi.amp.values[:,None]-lo.amp.values)<=.01))
        if not len(u):
            assert key not in ref.index
        else:
            assert ref.loc[key,'pairs']==len(u)
            x=hi.iloc[u].reset_index(drop=True);y=lo.iloc[v].reset_index(drop=True)
            out=pd.DataFrame(dict(market=key[0],date=key[1],fw=x.family_id,fl=y.family_id))
            for k in ['O','N','V']:
                out[k]=(x[k]>y[k]).astype(int)+.5*(x[k]==y[k])
                assert abs(out[k].mean()-ref.loc[key,k])<1e-12
            out['both']=x.hist100&y.hist100
            out['orig']=np.where(x.rep&y.rep,(x.position<y.position).astype(float),np.nan)
            allpairs.append(out)
        rec=dict(market=key[0],date=key[1])
        for k,mask in [('orig10',d.position.between(1,10)),('orig2',d.position.between(1,2)),('u109',d.u109),('f7',d.f7),('held',d.held)]:
            s=d[mask&d.valid]
            rec[k+'w']=s.up.sum();rec[k+'l']=s.dn.sum();rec[k+'n']=len(s)
        cov.append(rec)
    put(cov,'pipeline')
    p=pd.concat(allpairs,ignore_index=True)
    assert len(p)==ref.pairs.sum()
    result=[]
    for m,d in p.groupby('market'):
        def measure(b,key):
            val=b.groupby('date')[['O','N','V','orig']].mean()
            return dict(market=m,case=key,months=len(val),pairs=len(b),gain=(val.N-val.O).mean(),**val.mean().to_dict())
        result.append(measure(d,'all'))
        result.append(measure(d[d.both],'hist100'))
        for family in np.union1d(d.fw,d.fl):result.append(measure(d[(d.fw!=family)&(d.fl!=family)],'drop'+str(family)))
    put(result,'familycheck')
    a=get('accounts');assert len(a)==72 and a['diff'].max()==0 and a.error.max()<1e-7
    assert len(get('controls'))==24
    for m in M:
        nav=read(122,'nav_'+m+'.csv.gz');orders=read(122,'orders_'+m+'.csv.gz')
        for r in a[a.market==m].itertuples():
            v=nav[nav.date>='2022'][r.key]
            assert abs((v.iloc[-1]/v.iloc[0])**(1/r.years)-1-r.cagr)<1.e-10
            assert abs((v/v.cummax()-1).min()-r.maxdd)<1.e-10
            assert len(orders[(orders.date>='2022')&(orders.key==r.key)])==r.orders
    print(len(p),'matched, 72 ledgers checked')
if __name__=='__main__':main()
