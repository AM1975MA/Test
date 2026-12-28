"""Solo storico W21-N. Eseguire dalla radice di replica con W21 e i suoi input."""
import os,sys,hashlib
from pathlib import Path
assert __debug__
ROOT=Path.cwd()
sys.path.insert(0,str(ROOT/'W21'))
from layers21 import *
from scipy.stats import rankdata
BASE=ROOT/'W21N'
P=A.P
def same(x,y):
    np.testing.assert_array_equal(x,y)
def digest(a):
    return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def cal(d):
    return str(d.date())

def s11(g,pred):
    # Ridurre fisicamente la matrice prima del trimestre seguente e oscurare
    # i target immaturi. Secondo calcolo alternativo con minimi quadrati.
    result=[]
    for q in range(pd.Period('2024-01','M').ordinal,pd.Period('2026-11','M').ordinal,3):
        data=pred[pred[:,9]<q+3]
        te=data[:,9]>=q
        x=data[:,:12].copy()
        x[x[:,10]>=q,6:9]=np.nan
        act=model.from_pairs(x)
        np.testing.assert_allclose(act[te,12:],data[te,12:],rtol=0,atol=1.e-11)
        fit=x[np.isfinite(x).all(1)&(x[:,10]<q)]
        assert (fit[:,9]<q).all()
        w=np.zeros(len(fit))
        nm=[]
        for j in range(3):
            use=fit[:,11]==j
            months,idx,num=np.unique(fit[use,9],return_counts=True,return_inverse=True)
            assert len(months)>=12
            nm.append(len(months))
            w[use]=1/(3*len(months)*num[idx])
        ok=te&np.isfinite(x[:,:6]).all(1)
        vals=fit[:,:6];mean=w@vals;sd=np.sqrt(w@((vals-mean)**2))
        sd[sd<1e-10]=1
        X=np.clip((vals-mean)/sd,-3,3)
        Y=fit[:,6:8]
        X0=X-w@X
        W=np.sqrt(w)[:,None]
        coef=np.linalg.lstsq(np.vstack([X0*W,np.eye(6)]),
              np.vstack([(Y-w@Y)*W,np.zeros((6,2))]),rcond=None)[0]
        out=w@Y+(np.clip((x[ok,:6]-mean)/sd,-3,3)-w@X)@coef
        out[:,0]=np.clip(out[:,0],0,1)
        err=np.abs(out-data[ok,12:]).max(initial=0)
        assert err<1.e-10
        result.append((g,str(pd.Period(ordinal=q,freq='M')),str(pd.Period(ordinal=int(fit[:,10].max()),freq='M')),min(nm),len(fit),int(ok.sum()),err))
    return result

def ridge(m,p,keep):
    # Generatore per prefissi. I rendimenti obiettivo sono costruiti soltanto
    # alla prima data di previsione che soddisfa il distacco 21+5.
    times=[]; pending=[];summ=[];d=model.market(m).days
    _,l,_,o=C.raw[m]
    months=np.flatnonzero(~d.to_period('M').duplicated())
    for i,day in enumerate(months[:-1]+1):
        h=day+o
        ok,F=feats[m][i]
        ids=np.flatnonzero(ok&keep)
        v=rankdata(F[ids],axis=0,nan_policy='omit')
        f=np.nan_to_num((v/np.nanmean(v,0)-1)*np.sqrt(3))
        while pending and pending[0][0]+26<=h:
            j,z,x=pending.pop(0)
            y=l[j+21,z]-l[j,z]
            a=np.isfinite(y)
            if a.sum()<=10:continue
            u=x[a]-x[a].mean(0)
            summ.append((u.T@u/a.sum(),u.T@P.ranking.rank(y[a])/a.sum(),j+21))
        pending.append((h,ids,f))
        if len(summ)<12:continue
        gram=np.mean([v[0] for v in summ],0)
        rhs=np.mean([v[1] for v in summ],0)
        beta=np.array([np.linalg.solve(gram+t*np.eye(9),rhs) for t in (.1,.01,1.)])
        pairs=ids[np.argsort(-f@beta.T,axis=0,kind='stable')[:2].T]
        ix=len(times)
        mat=summ[-1][2]
        same(p['pair'][ix],pairs)
        np.testing.assert_allclose(p['betas'][ix],beta,rtol=0,atol=1.e-11)
        same(p['timing'][ix],[h,mat,len(summ)])
        assert mat<=h-5 and p['I'][ix]==day
        times.append((day,mat-o,h-mat,len(summ)))
    assert len(times)==len(p['I'])
    return {i:(mat,gap,n) for i,mat,gap,n in times}

def work(g):
    pp,pred=extract(g)
    quarters=s11(g,pred)
    rows=[];detail=[];accounts=[]
    for m in M:
        z=model.market(m);d=z.days;en=z.n-1
        mo=np.flatnonzero(~d.to_period('M').duplicated())
        assert len(mo)==83 and mo[-1]==en
        init,st=mo[27],mo[48]
        p=pp[m];keep=U[f'{g}_{m}_B'];admit=np.r_[keep,True,True]
        timing=ridge(m,p,keep)
        raw=A.assembly(m,z,p)
        lib=C.getlib(m,p,pred)
        assert admit[raw[init:en]].all() and admit[lib[0][:,init:en]].all()
        with np.load(A.W/'ris'/g/(m+'_B.npz')) as w:
            for field,a in zip(fields,lib):same(a,w['target_'+field])
        R=tuple(a[0] for a in lib)
        D=A.finalvote(lib,A.vote(raw)['D'],z.cash,C.ensemble(lib,z.cash)[2:])
        F=layers(D,1,0,True)
        R0=layers(R,0,1,False)
        np.testing.assert_allclose(R0[1].sum(1),R[1].sum(1),atol=2e-15,rtol=0)
        two=(R[1]>0).sum(1)==2
        same(R0[1][two,0],R0[1][two,1])
        rv,rf=A.run(m,R,init,mo[80])
        fv,ff=A.run(m,F,init,mo[80])
        scale=np.ones(z.n)
        for a,b,c,h in zip(mo[35:69],mo[47:81],mo[48:82],mo[49:83]):
            assert c-b>=18 and d[b].to_period('M').ordinal-d[a].to_period('M').ordinal==12
            def vol(v):
                t=v[a-init:b-init+1]
                assert np.isfinite(t).all() and min(t)>0
                return (t[1:]/t[:-1]-1).std(ddof=1)*np.sqrt(252)
            # Entrambe le storie sono ricalcolate con arresto obbligatorio al taglio.
            for pl,ref,orders in ((R,rv,rf),(F,fv,ff)):
                t,u=A.run(m,pl,init,b)
                same(t,ref[:b-init+1]);same(u,orders[orders['day']<b])
            ratio=min(1.,vol(rv)/vol(fv))
            assert 0<ratio<=1
            scale[c:h]=ratio
            mat,gap,n=timing[c+1]
            rows.append((g,m,cal(d[c]),cal(d[h]),cal(d[a]),cal(d[b]),int(c-b),cal(d[c+1]),cal(d[mat]),gap,n,ratio))
        X=(F[0],F[1]*scale[:,None],*F[2:])
        plans={'D':D,'XD101':X,'R010':R0}
        with np.load(ROOT/f'W21/privato/{g}_{m}.npz') as prev:
            same(prev['dates'],d.values);same(prev['cuts'],mo[47:81])
            for label,plan in plans.items():
                same(plan[0][st:en],prev[label+'_ids'])
                same(plan[1][st:en],prev[label+'_w'])
                same(plan[2][st:en],prev[label+'_mode'])
                same((~plan[3].astype(bool))[st:en],prev[label+'_stopcode'])
                same(plan[4][st:en],prev[label+'_cap'])
                same(plan[5][st:en],prev[label+'_shock'])
                assert not prev[label+'_gate'].any()
                for sc in stress:
                    key=label+('' if sc=='base' else '_'+sc)
                    v,f,lim,err,cash=A.run(m,plan,st,en,sc,True)
                    assert keep[f['id']].all()
                    same(v,prev[key]);same(f,prev[key+'_ord'])
                    if sc=='base':
                        for b in mo[49:83]:
                            val,orders=A.run(m,plan,st,b)
                            same(val,v[:b-st+1]);same(orders,f[f['day']<b])
                    accounts.append((g,m,label,sc,len(f),int(f['stop'].sum()),err,digest(v),digest(f)))
        detail.append((g,m,int(keep.sum()),len(timing),min(v[1] for v in timing.values()),min(v[2] for v in timing.values()),len(z.ix)))
    print('Verificato',g,flush=True)
    return rows,detail,accounts,quarters

if __name__=='__main__':
    cat=P.allcat
    for j in range(1,16):
        a,b=f'{j:02}A',f'{j:02}B'
        assert (cat[a]^cat[b]).all() and cat.groupby('gruppo17')[a].nunique().max()==1
        for m in M:
            for k in (a,b):
                same(cat.loc[cat.market==m,k].to_numpy(),U[f'{k}_{m}_B'])
            assert U[f'FULL_{m}_B'].all()
    C.raw={m:C.pre(m) for m in M}
    feats={}
    for m in M:
        z=model.market(m)
        same(cat.loc[cat.market==m,'ticker'].to_numpy(),z.q['tickers'][:-2])
        _,l,_,o=C.raw[m]
        starts=np.flatnonzero(~z.days.to_period('M').duplicated())[:-1]+1+o
        feats[m]=[P.feature(l[h-127:h]) for h in starts]
    with mp.get_context('fork').Pool(int(os.getenv('JOBS',4))) as pool:
        out=pool.map(work,groups,chunksize=1)
    for i,(name,headers) in enumerate([
        ('finestre','gruppo area inizio saldo inizio_vol taglio distacco ridge target_maturato embargo gruppi_fit fattore_XD101'),
        ('universi','gruppo area titoli fit_ridge embargo_min gruppi_min eventi_storici'),
        ('repliche','gruppo area modello scenario ordini stop errore_saldo sha_nav sha_ordini'),
        ('trimestri','gruppo trimestre ultima_maturazione mesi_min righe_fit previsioni errore_S11')]):
        a=pd.DataFrame([row for result in out for row in result[i]],columns=headers.split())
        a.to_csv(BASE/'privato'/(name+'.csv'),index=False,float_format='%.16g')
        print(name,len(a))
