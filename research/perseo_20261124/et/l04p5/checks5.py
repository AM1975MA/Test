"""L04P5. Analisi per decisione, bersaglio, campione e calibrazione."""
import os
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[k]='1'
import numpy as np,pandas as pd,subprocess
for f in ['locked','input','eq17']:subprocess.run(['sha256sum','--quiet','-c','p5/'+f+'.sha256'],check=True)
def score(sel):
    b=np.flatnonzero(pair);p=prev[b];st=u[b]==u[p]
    old=S[p]==u[p];old0=S[b]==u[b]
    x=np.flatnonzero(sel&ex)
    df=pd.DataFrame(dict(t=t[x],f=fam[x]));w=1/df.groupby(['t','f']).f.transform('size')
    w=(w/w.groupby(df.t).transform('sum')).to_numpy()
    for j,k in enumerate(names):
        call=C[:,j];right=call[b]==u[b];earlier=call[p]==u[p]
        scores=[np.average(call[x][u[x]==h]==h,weights=w[u[x]==h]) for h in (1,-1)]
        hit=(~st)&earlier&right;orig=(~st)&old&old0
        change=sel&(call!=S)
        rec=dict(m=m,g=g,target=target,method=k,n=sel.sum(),known=(sel&ok).sum(),ext=len(x),
            BA=np.mean(scores)*100,stable=sum(st),reversed=sum(~st),false=sum(st&(earlier!=right)),harm=sum(st&earlier&~right),
            exact=sum(hit),lost=sum(orig&~hit),gained=sum(~orig&hit),oldOKstable=sum(st&old),oldOKrev=sum(~st&old),
            harmS=sum(st&old&~right),exactS=sum(~st&old&right),right2=sum(right),changes=sum(change),days=len(set(t[change])),families=len(set(fam[change])),
            known_changes=sum(change&ok),small_changes=sum(change&ok&~ex),saved=sum(change&ex&(s*y>0)),missed=sum(change&ex&(s*y<0)),
            affected_pairs=sum(change[b]|change[p]),lost_1=sum(orig&~hit&change[p]),lost_2=sum(orig&~hit&change[b]),gained_1=sum(~orig&hit&change[p]),gained_2=sum(~orig&hit&change[b]))
        rows.append(rec)
        if target!='Q':continue
        base=main[(main.m==m)&(main.g==g)&(main.method==k)].iloc[0]
        for field in ['BA','false','harm','exact','lost','gained']:np.testing.assert_allclose(rec[field],base[field],atol=1e-7,rtol=0.)
        if k not in ('Geo','Opposite','Breadth') or g!='A2_dec':continue
        for d in np.unique(t[change]):
            h=(t==d)&change;z=np.where(h,S,call)
            a1=z[b]==u[b];a2=z[p]==u[p];now=(~st)&a1&a2
            omit.append(dict(m=m,g=g,method=k,date=dates[d],n=sum(h),known=sum(h&ok),families=len(set(fam[h])),stay=sum(h&ex&(s*y>0)),turn=sum(h&ex&(s*y<0)),
                false_without=sum(st&(a1!=a2)),harm_without=sum(st&a2&~a1),exact_without=sum(now),lost_without=sum(orig&~now),gained_without=sum(~orig&now)))
        for h in np.flatnonzero(change):
            private.append(dict(m=m,method=k,date=dates[t[h]],ticker=r['names'][int(X[h,1])],family=fam[h],prior=int(s[h]),actual=y[h],p_sync=a['prob'][t[h],0,5],p_turn=a['prob'][t[h],1,5],as_second=int(pair[h]),as_first=int(np.any(pair&(prev==h)))))
main=pd.read_csv('p5/summary.csv')
rows=[];omit=[];private=[];shifts=[];association=[]
for m in ('TR','USA','EU'):
    r=dict(np.load('priv2/'+m+'.npz'));a=dict(np.load('privP5/'+m+'.npz'));prev=np.load('priv4/'+m+'.npz')['prev']
    C=a['calls'];names=a['labels'];X=r['X'];t=X[:,-1].astype(int);fam=X[:,2].astype(int);s=a['s'];S=C[:,0];dates=r['dates']
    for target,y in [('Q',np.load('priv3/y'+m+'.npy')),('EQ17',np.load('privP3/eq'+m+'.npz')['y'])]:
        ok=np.isfinite(y);ex=ok&(abs(y)>=.03);u=np.sign(y)
        for g in ['A2_dec','cat']:
            sel=(r['bits'][-1]&(1<<list(r['groups']).index(g)))!=0
            pair=sel&ex&(prev>=0)&sel[prev]&ex[prev]
            score(sel)
            if target=='Q':
                b=np.flatnonzero(pair);p=prev[b];st=u[b]==u[p]
                h=pd.read_csv('p5/outcomes.csv').query('m==@m')
                for k,events in [('sync',h.changed.to_numpy()),('direction',h.turn.to_numpy())]:
                    for value in (0,1):
                        valid=events[t[b]]==value
                        dates0=np.unique(t[b][valid]);means=[1-st[t[b]==d].mean() for d in dates0]
                        association.append(dict(m=m,g=g,target=k,event=value,n=valid.sum(),turns=sum(valid&~st),months=len(means),avg=np.mean(means)))
                if g!='A2_dec':continue
                for rule,block in [('Geo',a['prob'][:,0,5]<.5),('Opposite',a['prob'][:,0,5]>=.5),('Breadth',a['prob'][:,1,5]<.5)]:
                    for delay in range(34):
                        z=np.where(np.roll(block,delay)[t],C[:,1],S)
                        if not delay:assert np.array_equal(z,C[:,list(names).index(rule)])
                        good=(z[p]==u[p])&(z[b]==u[b]);orig=(S[p]==u[p])&(S[b]==u[b])
                        shifts.append(dict(m=m,method=rule,delay=delay,n=sum(sel&(z!=S)),false=sum(st&(z[p]!=z[b])),harm=sum(st&(z[p]==u[p])&(z[b]!=u[b])),
                           exact=sum(~st&good),lost=sum(~st&orig&~good),gained=sum(~st&~orig&good)))
for fn,z in [('origins',rows),('omit',omit),('shifts',shifts),('association',association)]:pd.DataFrame(z).to_csv('p5/'+fn+'.csv',index=False,float_format='%.10g')
pd.DataFrame(private).to_csv('privP5/decisions.csv',index=False,float_format='%.12g')
print('CHECKS_OK')

