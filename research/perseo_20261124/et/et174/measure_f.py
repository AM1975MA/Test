"""ET174 F. Separare previsione e conto. Nessuna riscelta dopo il confronto."""
import numpy as np,pandas as pd
from infer import M,D,join,bands,read,save
def run():
    K=['m','date','fav','mate']
    v=read('pairs').merge(read('balance_plan'),on=K,how='left',validate='1:1')
    b=join('f_account');pm=join('f_mesi','.csv.gz');o=join('f_omit');par=join('f_parity')
    qc=join('f_riconciliazione','.csv.gz')
    assert qc[['max_nav','max_quantity','max_cash','max_native']].max().max()<1.e-7 and qc.min_cash.min()>-1.e-7
    assert len(b)==72 and len(par)==24
    pm=pm[pm.month>='2024-01'].copy()
    assert len(pm)==3*34*4*6 and not pm.duplicated(['market','arm','scenario','month']).any()
    A=read('accounts')
    for arm in ['UNICA','F7']:
        pd.testing.assert_frame_equal(A[A.arm==arm].reset_index(drop=True),b[b.arm==arm].reset_index(drop=True),check_exact=True)
    family={f:{} for f in ('MSE','hit','econ')}
    L=[];T=[];O=[];R=[];Y=[];E=[];J=[]
    for m in M:
        a=v[v.m==m].set_index('month')
        h=a[a.valid]
        u=b[(b.m==m)&(b.sc=='base')].set_index('arm')
        z=h.spread
        losses=[];hits=[]
        for i in range(3):
            y=h['spread'+str(i)];flag=a['conflict'+str(i)].eq(1)
            use=flag.loc[h.index];choice=h.hit.where(~use,1-h.hit)
            loss=(100*(y-z))**2;losses.append(loss);hits.append(choice)
            L.append(dict(m=m,v='M'+str(i),plans=flag.sum(),n=len(z),conflicts_valid=use.sum(),
                     diff_M1=(flag!=a.conflict1.eq(1)).sum(),mse=loss.mean(),zero=(100*z).pow(2).mean(),
                     sat=choice.mean(),fav=h.hit.mean(),wins=h.hit[use].sum(),vs_u=u.cagr['M'+str(i)]-u.cagr.UNICA))
        family['MSE'][m,'zero']=(100*z)**2-losses[2];family['MSE'][m,'M1']=losses[1]-losses[2]
        family['hit'][m,'UNICA']=hits[2]-h.hit;family['hit'][m,'50']=hits[2]-.5
        for sc in ['base','cost','lag','joint']:
            s=b[(b.m==m)&(b.sc==sc)].set_index('arm')
            bm=pm[(pm.market==m)&(pm.scenario==sc)].pivot(index='month',columns='arm',values='log').sort_index()
            assert np.allclose(bm.sum().loc[s.index],s.log,atol=1.e-10,rtol=0)
            for x in s.itertuples():
                E.append(dict(m=m,sc=sc,arm=x.Index,cagr=x.cagr,dd=x.maxdd,vs_u=x.cagr-s.cagr.UNICA,vs_f=x.cagr-s.cagr.F7,
                              vs_m1=x.cagr-s.cagr.M1,dd_worse=s.maxdd.UNICA-x.maxdd,orders=x.orders,stops=x.stops))
            if sc=='base':
                for ref in ('UNICA','F7'):family['econ'][m,ref]=12*(bm.M2-bm[ref])
                T.append(pd.DataFrame(dict(m=m,month=bm.index,log_M2=bm.M2,log_U=bm.UNICA,log_M1=bm.M1)).reset_index(drop=True))
        for x in o[o.m==m].itertuples():
            O.append(dict(m=m,date=x.date,fav=x.fav,mate=x.mate,days=x.days,without=x.cagr,
                         without_vs_u=x.cagr-u.cagr.UNICA,impact=u.cagr.M2-x.cagr))
    F=pd.DataFrame(E);OM=pd.DataFrame(O)
    I=pd.concat([bands(pd.DataFrame(obj),k) for k,obj in family.items()],ignore_index=True)
    for k,obj in family.items():
        for (m,ref),diff in obj.items():
            vals=diff.sort_values(ascending=False,kind='stable')
            R.append(dict(family=k,m=m,ref=ref,n=len(diff),mean=diff.mean(),best3=' '.join(vals.index[:3]),
                     without_best3=vals.iloc[3:].mean(),without_worst3=vals.iloc[:-3].mean()))
            for year,vv in diff.groupby(diff.index.str[:4]):
                Y.append(dict(family=k,m=m,ref=ref,year=year,n=len(vv),mean=vv.mean()))
    R=pd.DataFrame(R)
    for k in ('MSE','hit'):
        for ref,df in R[R.family==k].groupby('ref'):
            sub=I[(I.family==k)&(I.ref==ref)&(I.block==6)]
            for j in df.itertuples():J.append([k,j.m,ref,'vantaggio',j.mean,'> 0',j.mean>0])
            J.append([k,'tutti',ref,'almeno un limite inferiore positivo',sub.lo.max(),'> 0',sub.lo.max()>0])
    for m in M:
        q=F[(F.m==m)&(F.arm=='M2')].set_index('sc')
        x=OM[OM.m==m].without_vs_u.min();r=R[(R.family=='econ')&(R.m==m)&(R.ref=='UNICA')].without_best3.iloc[0]
        for rule,value,lim,test in [('CAGR base',q.vs_u.base,'>= 0.005',q.vs_u.base>=.005),
                   ('CAGR vs F7',q.vs_f.base,'>= 0',q.vs_f.base>=0),
                   ('min stress',q.vs_u.drop('base').min(),'>= 0',q.vs_u.drop('base').min()>=0),
                   ('max danno DD',q.dd_worse.max(),'<= 0.01',q.dd_worse.max()<=.01),
                   ('omissioni',x,'> 0',x>0),('senza tre mesi migliori, log annuo',r,'> 0',r>0)]:
            J.append(['econ',m,'F7' if 'F7' in rule else 'UNICA',rule,value,lim,test])
    j=I[(I.family=='econ')&(I.ref=='UNICA')&(I.block==6)]
    J.append(['econ','tutti','UNICA','almeno un limite inferiore positivo',j.lo.max(),'> 0',j.lo.max()>0])
    J.append(['econ','tutti','UNICA','nessun limite superiore negativo',j.hi.min(),'>= 0',j.hi.min()>=0])
    gates=pd.DataFrame(J,columns='family m ref test value threshold passed'.split())
    for name,obj in [('accounts',b),('gains',F),('parity',par),('identity',join('f_identity')),('control',qc),
                   ('local',L),('monthly',pd.concat(T)),('omissions',OM),('bands',I),('gates',gates),
                   ('stability',R),('annual',Y)]:save(pd.DataFrame(obj),'f_'+name+'.csv')
    print(pd.DataFrame(L).round(5).to_string(index=False))
    print(F[F.arm=='M2'].iloc[:,:9].round(5).to_string(index=False))
    print(gates.groupby('family').passed.agg(['sum','count','all']))
if __name__=='__main__':run()
