"""W23. Aggiornare lo stop nel motore delle etichette e nel conto titoli."""
import os,sys
from pathlib import Path
assert __debug__
root=Path.cwd()
sys.path.insert(0,str(root/'W21N'))
import collaudo as K
from collaudo import A,C,U,M,P,conto,model,groups,layers,np,pd,mp,stress,same
out=root/'W23/privato'
def selectdist(m,d):
    assert d.shape==orig[m].shape and .055<=d.min()<=d.max()<=.12
    # Due dizionari distinti, separati per processo, per S11 e per il conto finale.
    model.market(m).q['dist']=d
    conto.carica(m)['dist']=d
    assert A.Dist(m,np.ones(len(d),bool)).val is model.market(m).q['dist']
def s11flip(m,pr):
    return model.signal(model.path(m,0,'NO_CLUSTER'),pr,'C')
def scale(F,s):
    return (F[0],F[1]*s[:,None],*F[2:])
def form(m,p,pred,keep):
    z=model.market(m);lib=C.getlib(m,p,pred)
    raw=A.assembly(m,z,p)
    admit=np.r_[keep,True,True]
    assert admit[raw[z.start:-1]].all() and admit[lib[0][:,z.start:-1]].all()
    D=A.finalvote(lib,A.vote(raw)['D'],z.cash,C.ensemble(lib,z.cash)[2:])
    R=tuple(a[0] for a in lib)
    assert D[3].all() and not R[3].any()
    return D,R,layers(D,1,0,True),layers(R,0,1,False)
def work(g):
    stats=[];ratios=[];checks=[];quarters=[];liq=[]
    for m in M:selectdist(m,orig[m])
    pp,base=K.extract(g)
    tag={'O':orig}
    for v in ['I','A']:
        with np.load(out/f'distanze/{g}_{v}.npz') as t:tag[v]={m:t[m] for m in M}
    prediction={'O':base}
    for v in ['I','A']:
        for m in M:selectdist(m,tag[v][m])
        pred=model.train(('NO_CLUSTER',0))
        np.testing.assert_allclose(pred[:,[0,1,2,3,4,5,6,8,9,10,11,12]],base[:,[0,1,2,3,4,5,6,8,9,10,11,12]],rtol=0,atol=1.e-10)
        if g=='FULL' and v=='I':same(pred,base)
        quarters.extend([(v,*r) for r in K.s11(g,pred)])
        prediction[v]=pred
    np.savez_compressed(out/f'{g}_s11.npz',**prediction)
    for m in M:
        z=model.market(m); d=z.days; en=z.n-1
        mo=np.flatnonzero(~d.to_period('M').duplicated())
        assert len(mo)==83 and mo[-1]==en
        init,st=mo[27],mo[48]
        years=(d[en]-d[st]).days/365.2425
        keep=U[f'{g}_{m}_B'];admit=np.r_[keep,True,True]
        timing=K.ridge(m,pp[m],keep)
        data=dict(dates=d.values,init=init,start=st,month=mo[48:83]-st,cuts=mo[47:81])
        with np.load(root/f'W21/privato/{g}_{m}.npz') as prev:
            same(prev['dates'],d.values); same(prev['cuts'],mo[47:81])
            for v in ['O','I','A']:
                selectdist(m,tag[v][m])
                D,R,F,R0=form(m,pp[m],prediction[v],keep)
                if v=='O':
                    refR=R;D0=D
                    rv,rf=A.run(m,R,init,mo[80])
                    data['rv']=rv;data['rf']=rf
                else:
                    for x,y in zip(R,refR):same(x,y)
                fv,ff=A.run(m,F,init,mo[80])
                assert keep[ff['id']].all() and keep[rf['id']].all()
                data['fv_'+v]=fv;data['ff_'+v]=ff
                sx=np.ones(z.n)
                for a,b,c,h in zip(mo[35:69],mo[47:81],mo[48:82],mo[49:83]):
                    assert c-b>=18 and d[b].to_period('M').ordinal-d[a].to_period('M').ordinal==12
                    def vol(nav):
                        t=nav[a-init:b-init+1]
                        assert np.isfinite(t).all() and min(t)>0
                        return (t[1:]/t[:-1]-1).std(ddof=1)*np.sqrt(252)
                    if v!='O':
                        t,u=A.run(m,F,init,b)
                        same(t,fv[:b-init+1]);same(u,ff[ff['day']<b])
                    elif v=='O':
                        t,u=A.run(m,R,init,b)
                        same(t,rv[:b-init+1]);same(u,rf[rf['day']<b])
                    sd1,sd2=vol(rv),vol(fv)
                    ratio=min(1.,sd1/sd2)
                    assert 0<ratio<=1
                    sx[c:h]=ratio
                    mat,gap,n=timing[c+1]
                    ratios.append((g,m,v,K.cal(d[c]),K.cal(d[a]),K.cal(d[b]),int(c-b),gap,n,sd1,sd2,ratio))
                X=scale(F,sx)
                if v=='O':
                    sx0=sx.copy();X0=X
                    plans={'D':D,'XD101':X,'R010':R0,'R':R}
                elif v=='I':
                    plans={'D_I':D,'XD101_I':X,'D_EXT':D0,'X_EXT':X0,'X_SCALA_OLD':scale(F,sx0)}
                else:
                    plans={'D_A':D,'XD101_A':X}
                data['scala_'+v]=sx
                flips=s11flip(m,prediction[v])!=s11flip(m,base)
                df=prediction[v][:,11]==M.index(m)
                diff=np.abs(prediction[v][df,7]-base[df,7])>1e-12
                checks.append((g,m,v,int(diff.sum()),int(flips.sum()),np.sum((D0[0][st:en]!=D[0][st:en]).any(1)),np.sum((np.abs(D0[1][st:en]-D[1][st:en])>1e-12).any(1)),np.sum(abs(sx[mo[48:82]]-sx0[mo[48:82]])>1e-12)))
                for lab,plan in plans.items():
                    ids,w=plan[:2]
                    assert admit[ids[st:en]].all() and w.min()>=0 and w.sum(1).max()<=1+1e-10
                    for fld,x in zip(A.fields,plan):data[lab+'_'+fld]=x[st:en]
                    if lab=='R010':
                        same(w.sum(1),R[1].sum(1));two=(R[1]>0).sum(1)==2
                        same(w[two,0],w[two,1])
                    for sc in stress:
                        key=lab+('' if sc=='base' else '_'+sc)
                        nav,f,lim,err,cash=A.run(m,plan,st,en,sc,True)
                        assert keep[f['id']].all() and (f['day']<en).all()
                        if v=='O':
                            same(nav,prev[key]);same(f,prev[key+'_ord'])
                        if v=='I' and g=='FULL':
                            old=('D' if lab.startswith('D') else 'XD101')+('' if sc=='base' else '_'+sc)
                            same(nav,prev[old]);same(f,prev[old+'_ord'])
                        if sc=='base' and lab in ('D_I','XD101_I','D_A','XD101_A'):
                            for c in mo[49:83]:
                                n2,f2=A.run(m,plan,st,c)
                                same(nav[:len(n2)],n2);same(f[f['day']<c],f2)
                        data[key]=nav;data[key+'_ord']=f
                        r=nav[1:]/nav[:-1]-1
                        dd=(nav/np.maximum.accumulate(nav)-1).min()
                        sample=nav[mo[[48,60,72,82]]-st]
                        stats.append([g,m,sc,lab,100*((nav[-1]/10000)**(1/years)-1),100*dd,nav[-1],np.sqrt(252)*r.mean()/r.std(ddof=1),100*np.sqrt(252)*r.std(ddof=1),len(f),int(f['stop'].sum()),f['fee'].sum(),lim,err,cash,*list(100*(sample[1:]/sample[:-1]-1))])
                        if m=='TR':
                            a=f[f['qty']>0];i,j=a['day'],a['id'];qty=a['qty']
                            med=conto.griglia(m,True)[5][i,j];vv=volTR[i,j]
                            liq.append([g,sc,lab,len(a),sum(~(vv>0)),sum((vv>0)&(qty>vv)),sum(~(med>0)),sum((med>0)&(qty>.01*med+1.e-9))])
        np.savez_compressed(out/f'{g}_{m}.npz',**data)
    print(g,flush=True)
    return stats,ratios,checks,quarters,liq
if __name__=='__main__':
    C.raw={m:C.pre(m) for m in M}
    orig={m:conto.carica(m)['dist'] for m in M}
    K.feats={}
    for m in M:
        z=model.market(m)
        same(P.allcat.loc[P.allcat.market==m,'ticker'].to_numpy(),z.q['tickers'][:-2])
        _,l,_,o=C.raw[m]
        starts=np.flatnonzero(~z.days.to_period('M').duplicated())[:-1]+1+o
        K.feats[m]=[P.feature(l[h-127:h]) for h in starts]
    with np.load(root/'conto_TR/barre.npz') as x:volTR=x['raw'][:,:,4].copy()
    with mp.get_context('fork').Pool(int(os.getenv('JOBS',5))) as pool:
        result=pool.map(work,groups,chunksize=1)
    for i,(name,cols) in enumerate([('conti','gruppo area scenario metodo CAGR maxDD saldo Sharpe vol ordini stop costi limitati erroreNAV cassaMin anno24 anno25 anno26'),('scale','gruppo area fonte mese inizio_vol taglio distacco embargo gruppi_fit vol_R vol_D101 coeff'),('propagazione','gruppo area fonte esiti_S11 decisioni_S11 giorni_coppie giorni_pesi mesi_scala'),('trimestri','fonte gruppo trimestre ultima_maturazione mesi_min righe_fit previsioni errore_S11'),('volumi','gruppo scenario metodo acquisti volume_assente sopra_volume med_assente sopra_uno_percento')]):
        a=pd.DataFrame([row for rows in result for row in rows[i]],columns=cols.split())
        a.to_csv(out/(name+'.csv'),index=False,float_format='%.16g')
        print(name,len(a))
