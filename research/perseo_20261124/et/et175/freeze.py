"""ET175 A–C. Le stime trimestrali vedono solamente esiti già maturi."""
import sys
from pathlib import Path
import numpy as np,pandas as pd
from scipy.special import softmax,logsumexp
from scipy.optimize import minimize
sys.path.insert(0,'q172/prova')
from rettifiche import carica
D=Path('et175')
M=['USA','EU','TR'];K=['market','date','ticker']
MODELS=['N','T','V','S']
T=['z5','z20','z50','abs20','dir','lv']
V=T+['lr','mix']
S=V+['balance','oriented','interaction']
PARAM={'T':T,'V':V,'S':S}
def rd(p,**kwargs):return pd.read_csv(p,float_precision='round_trip',**kwargs)
def save(t,name):
    extra=dict(compression={'method':'gzip','mtime':0}) if name.endswith('.gz') else {}
    pd.DataFrame(t).to_csv(D/name,index=False,**extra)
def loadfiles(prefix,cols):
    return pd.concat([rd(p,usecols=cols) for p in sorted(Path('et119/out').glob(prefix+'_*.gz'))],ignore_index=True)
def signals():
    a=loadfiles('forecast',K+['ok','rep','f7','family_id','position'])
    assert len(a)==120814 and a.ok.sum()==84278 and not a.duplicated(K).any()
    return a[a.ok].reset_index(drop=True)
def labels():
    return loadfiles('outcome',K+['end','complete','valid','up','dn'])
def single(t,d,dt,known):
    day=pd.DatetimeIndex(d['dates'])
    i=day.get_loc(dt);j=day.searchsorted(known,side='right')-1
    assert 50<=j<i and str(day[j].date())<=known<dt
    ids=pd.Index(d['names']).get_indexer(t.ticker)
    assert ids.min()>=0 and len(set(ids))==len(t)
    v=d['volume'][j-50:j+1,ids];c=d['close'][j-50:j+1,ids]
    ok=((c>0)&np.isfinite(c)).all(0)&np.isfinite(v[-1])&(v[-1]>0)&(((v>0)&np.isfinite(v)).sum(0)>=45)
    a=t.copy();a['known']=known;a['used']=str(day[j].date());a['prev']=str(day[i-1].date())
    r=np.diff(np.log(np.where(c>0,c,np.nan)),axis=0)
    x=r[-10:];sd=r[:40].std(axis=0,ddof=1);recent=x.std(axis=0,ddof=1)
    trend=r[-20:].sum(0);mom=trend/20
    # Guard for unchanged endpoints with roundoff in the telescoping sum.
    ok=ok&(c[-1]!=c[-21])&(trend!=0)&(sd>0)&np.isfinite(recent)
    with np.errstate(divide='ignore',invalid='ignore'):
        for h in (5,20,50):a['z'+str(h)]=np.clip(r[-h:].sum(0)/(sd*np.sqrt(h)),-5,5)
        a['lv']=np.log(sd);a['ratio']=recent/sd
        a['lr']=np.clip(np.log(a.ratio),-2,2)
        den=(x*x).sum(0)
        a['balance']=np.divide((x*abs(x)).sum(0),den,out=np.zeros(len(t)),where=den>0)
    a['speed']=mom;a['dir']=np.sign(trend);a['abs20']=abs(a.z20)
    a['mix']=a.lr*a.abs20;a['oriented']=a.dir*a.balance;a['interaction']=a.lr*a.oriented
    a.loc[~ok,S+['ratio','speed']]=np.nan
    a['avail']=ok;a['event']=ok&(a.dir>0)&(a.ratio>1)
    a['cut']=str(pd.Period(dt,freq='Q').start_time.date())
    assert np.isfinite(a.loc[ok,S]).all().all()
    return a
def actual(t,d,days5=False):
    dt=t.date.iloc[0];end=t.end.iloc[0]
    assert t.complete.all() and t.end.nunique()==1
    i,j=pd.DatetimeIndex(d['dates']).get_indexer([dt,end])
    ids=pd.Index(d['names']).get_indexer(t.ticker);assert j>i>=0 and ids.min()>=0
    op=d['open'][[i,j]][:,ids];vol=d['volume'][[i,j]][:,ids]
    good=((op>0)&np.isfinite(op)&(vol>0)&np.isfinite(vol)).all(0)
    assert np.array_equal(good,t.valid)
    ret=np.full(len(t),np.nan);ret[good]=op[1,good]/op[0,good]-1
    speed=np.log1p(ret)/(j-i);aligned=speed*t.dir.to_numpy()
    lab=np.where(t.avail&good,np.where(aligned>abs(t.speed),0,np.where(aligned<0,1,2)),-1)
    if not days5:return lab
    h=i+5;assert h<=j
    op5=d['open'][h,ids];v5=d['volume'][h,ids]
    ret5=np.full(len(t),np.nan);z=good&np.isfinite(op5)&(op5>0)&(v5>0)&np.isfinite(v5)
    ret5[z]=op5[z]/op[0,z]-1
    return lab,ret,speed,ret5,j-i
def fit(a,u,cols,weights):
    X=a[cols].to_numpy();mean=weights@X
    sd=np.sqrt(weights@((X-mean)**2));sd=np.where(sd>1.e-10,sd,1)
    Z=np.column_stack([np.ones(len(X)),(X-mean)/sd])
    Y=np.eye(3)[a.label.to_numpy(int)]
    def objective(w):
        B=w.reshape(-1,3)
        score=Z@B
        loss=weights@(logsumexp(score,axis=1)-(Y*score).sum(1))+.005*np.sum(B[1:]**2)
        g=Z.T@((softmax(score,axis=1)-Y)*weights[:,None]);g[1:]+=.01*B[1:]
        return loss,g.ravel()
    fit=minimize(objective,np.zeros(3*Z.shape[1]),method='L-BFGS-B',jac=True,
                 options={'gtol':1.e-9,'ftol':1.e-14,'maxiter':600})
    assert fit.success and np.max(np.abs(fit.jac))<2.e-6
    beta=fit.x.reshape(-1,3)
    y=softmax(np.column_stack([np.ones(len(u)),(u[cols].to_numpy()-mean)/sd])@beta,axis=1)
    return y,mean,sd,beta,fit.nit,np.abs(fit.jac).max()
def weights(train):
    n=train.groupby('date').ticker.transform('size')
    w=(1/n/train.date.nunique()).to_numpy()
    assert np.isclose(w.sum(),1)
    return w
def decisions(pred):
    ref=rd('et174/plans.csv');rows=[]
    for p in ref.itertuples():
        t=pred[(pred.market==p.m)&(pred.date==p.date)&pred.f7].set_index('ticker')
        assert set(t.index)=={p.fav,p.mate} and (t.known==p.known).all()
        f=t.loc[p.fav];b=t.loc[p.mate]
        eligible=bool(f.event and b.avail)
        row=dict(m=p.m,date=p.date,known=p.known,used=f.used,a=p.a,b=p.b,fav=p.fav,mate=p.mate,
                 w_fav=p.w_fav,f_avail=f.avail,b_avail=b.avail,event=f.event,E=int(eligible),H22=p.x22)
        for k in ('T','V','S'):
            sf=f.dir*(f[k+'a']-f[k+'r']);sb=b.dir*(b[k+'a']-b[k+'r'])
            row['sf'+k]=sf;row['sb'+k]=sb
            row[k]=int(eligible and sf<sb)
        row['G']=row['H22']*row['S'];row['P']=row['S']
        row['boost']=int(eligible and row['sfS']>row['sbS'] and p.w_fav<.74)
        row['B']=row['S']-row['boost']
        rows.append(row)
    u=pd.DataFrame(rows);assert len(u)==102 and u.groupby('m').size().eq(34).all()
    return u
def run():
    universe=signals()
    targets=labels()
    s=rd('q172/inputs/Perseo_F29/results/signals.csv',usecols=['market','date','known']).set_index(['market','date'])
    allx=[];forecast=[];history=[];coef=[]
    for m in M:
        d=carica(m);pending=[];past=[]
        a=pd.concat([single(t,d,dt,s.loc[m,dt]['known']) for dt,t in universe[universe.market==m].groupby('date')],ignore_index=True)
        allx.append(a)
        for q,tr in a.groupby('cut'):
            if q>='2024-01-01':
                later=[]
                for dt in pending:
                    t=a[a.date==dt].merge(targets[(targets.market==m)&(targets.date==dt)],on=K,how='left',validate='1:1')
                    if not t.complete.all() or not (t.end.iloc[0]<q):
                        later.append(dt);continue
                    assert dt<t.end.iloc[0]<q
                    t['label']=actual(t,d)
                    past.append(t[t.label>=0])
                pending=later
                train=pd.concat(past,ignore_index=True)
                assert train.end.max()<q and train.date.nunique()>=12 and train.label.nunique()==3
                u=tr[tr.avail];w=weights(train);fr=w@np.eye(3)[train.label.to_numpy(int)]
                z=tr[K+['avail','event','dir','f7','known','used']].copy()
                info=dict(m=m,cut=q,last=train.end.max(),months=train.date.nunique(),rows=len(train),na=fr[0],nr=fr[1],no=fr[2])
                for name in MODELS:
                    if name=='N':y=np.tile(fr,(len(u),1))
                    else:
                        cols=PARAM[name]
                        y,mu,sd,beta,nit,grad=fit(train,u,cols,w)
                        info['nit'+name]=nit;info['err'+name]=grad
                        for j,col in enumerate(['constant']+cols):
                            coef.append(dict(m=m,cut=q,model=name,feature=col,mean=0 if j==0 else mu[j-1],
                                      sd=1 if j==0 else sd[j-1],acc=beta[j,0],rev=beta[j,1],rest=beta[j,2]))
                    assert np.allclose(y.sum(1),1) and np.min(y)>0
                    z.loc[u.index,[name+c for c in 'aro']]=y
                history.append(info);forecast.append(z)
            pending+=list(tr.date.unique())
        del d
    z=pd.concat(forecast,ignore_index=True);a=pd.concat(allx,ignore_index=True)
    p=decisions(z)
    assert len(z)==55088 and len(a)==84278 and len(history)==36
    save(a,'features.csv.gz');save(z,'pred.csv.gz');save(history,'training.csv');save(coef,'coeff.csv');save(p,'plans.csv')
    print(z.groupby('market')[['avail','event']].sum())
    print(p.groupby('m')[['event','E','T','V','S','G','boost','H22']].sum())
if __name__=='__main__':run()
