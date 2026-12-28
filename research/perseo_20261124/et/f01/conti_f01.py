"""F01. Griglia ricostruita, interventi sulla coppia e selezioni su percorsi continui."""
from pathlib import Path
import sys
P=Path(__file__).resolve().parent
Q=P/'privato'
sys.path.insert(0,str(P.parent/'W40'))
import motore40 as f
from motore40 import np,pd,w,metric
modi=['COPPIA','SOLO1','SOLO2','TUTTO1','TUTTO2','PARI']
def modifica(pl,j):
    ids,wt=pl[:2];valid=(wt>0).all(1);total=wt.sum(1)
    if j in (1,2,3,4):
        k=(j-1)%2
        if j>2:wt[valid,k]=total[valid]
        wt[:,1-k]=0
    if j==5:wt[valid,:]=total[valid,None]/2
    assert (wt[:-1]>=0).all() and (wt[:-1].sum(1)<=1.00001).all()
def sc(v,mo,days):
    mat=np.zeros((82,len(v)))
    for i in range(25,82):
        l=mo[max(0,i-37)];r=mo[i-1]
        assert mo[i]-r>=18 and l<r
        a=metric(v[:,l:r+1],days[l:r+1])
        mat[i]=np.clip(a['Calmar'],-5.,5.)+np.clip(a['Sortino'],-5.,5.)*.5
    return mat
def piano(ps,j,pick,ix,mo,until=82):
    end=mo[until]
    sel=pick[mo.searchsorted(ix[ix<end],side='right')-1]
    d=sel[ix[ix<end].searchsorted(np.arange(end),side='right')-1]
    pl=f.copia(ps[d[0]])
    for i in np.unique(d):
        ticks=np.flatnonzero(d==i)
        for k in (1,6,7):pl[k][ticks]=ps[i][k][ticks]
    modifica(pl,j)
    return pl
def job(pair):
    g,m=pair;z,ps,ix,alt,base,fore=f.prep(g,m);mo=z['mo'];end=mo[-1];days=pd.DatetimeIndex(z['dates']);keep=z['keep']
    with np.load(f.Q/f'run_{g}_{m}.npz') as ar:
        v0=ar['v'];lab=ar['nomi'].tolist();orders=ar['ordini'];lim=ar['lim'];score=ar['score'];picks=ar['scelte']
        np.testing.assert_equal(keep,ar['keep']);np.testing.assert_equal(mo,ar['mo'])
    assert len(mo)==83 and days[0]==pd.Timestamp('2020-01-02') and days[-1]==pd.Timestamp('2026-11-02') and len(days)==end+1
    book=f.options(fore);cache={};maxer=0
    def run(i):
        nonlocal maxer
        args=f.rules(ps,ix,end,alt,book,i,mo)
        sig=f.hashlib.sha256()
        for x in (args[0][1],args[0][6],args[0][7],*args[1:]):sig.update(x.tobytes())
        uid=sig.digest()
        if uid not in cache:
            v,o,_,er,*_=f.simulate(m,args,ix,end,keep);maxer=max(maxer,er)
            cache[uid]=(v,o)
        return cache[uid]
    V=np.stack([run(i)[0] for i in range(len(f.config))])
    np.testing.assert_equal(V[:8],base)
    sel,sco,last=f.scegli(V,mo,days)
    np.testing.assert_equal(sel,picks);np.testing.assert_equal(sco,score)
    np.testing.assert_equal(last[25:],mo[24:-2])
    np.testing.assert_equal(f.scegli(V[:,:mo[48]+1],mo[:49],days[:mo[48]+1])[0],sel[:,:48])
    for n,k in enumerate(lab):
        v,o=run(f.fixed[k] if k in f.fixed else sel[f.adaptive.index(k)])
        np.testing.assert_equal(v,v0[n]);np.testing.assert_equal(o,orders[lim[n]:lim[n+1]])
    cache.clear()
    rows=[];sl=[];sa=[];choice=[];pre=0
    def add(name,pl,res,scenario='cap_rit'):
        nonlocal maxer
        v,ff,lim,er=res
        assert keep[ff['id']].all() and er<1.e-7 and np.all(v>0)
        maxer=max(maxer,er)
        rows.append(w.record(m,g,name,scenario,ff,v,lim,w.exposure(m,v,ff),days))
    for j,key in enumerate(modi):
        for i,x in enumerate(ps):
            pl=f.copia(x);modifica(pl,j)
            result=w.run(m,'BP',pl,end,'cap_rit')
            if j==0:np.testing.assert_equal(result[0],base[i])
            sl.append(result[0]);add(key+'_'+str(i),pl,result)
        mat=sc(np.stack(sl[-8:]),mo,days)
        if j==0:np.testing.assert_equal(mat,sco[:,:8])
        choice.append(mat.argmax(1))
    for j,key in enumerate(modi):
        for nm,pick in [('F',np.zeros(82,int)),('T',choice[0]),('R',choice[j])]:
            pl=piano(ps,j,pick,ix,mo)
            v,ff,lim,er=w.run(m,'BP',pl,end,'cap_rit');sa.append(v)
            cut=mo[48];shr=piano(ps,j,pick[:48],ix,mo,48)
            for x in (0,1,6,7):shr[x][cut:]=0
            u,oo,*_=w.run(m,'BP',shr,cut,'cap_rit')
            np.testing.assert_equal(v[:cut+1],u);np.testing.assert_equal(ff[ff['day']<cut],oo);pre+=1
            if nm=='F':np.testing.assert_equal(v,sl[j*8])
            add(key+'_'+nm,pl,(v,ff,lim,er))
            if nm!='T':
                for s in w.scenes:
                    if s!='cap_rit':add(key+'_'+nm,pl,w.run(m,'BP',pl,end,s),s)
    # Diagnostica locale delle due posizioni ordinate alle revisioni mensili.
    L=w.mercato(m)[0]
    ii=mo[:-1]+1
    ids=ps[0][0][ii];ids=np.minimum(ids,L.shape[1]-1)
    ok=(ps[0][1][ii]>0).all(1)&(ii+21<=end)
    t=ii[ok]+63
    r=np.expm1(L[t[:,None]+21,ids[ok]]-L[t[:,None],ids[ok]])
    usable=np.isfinite(r).all(1)
    np.savez_compressed(Q/f'conti_{g}_{m}.npz',v=V,slots=sl,adapt=sa,sel=choice,local=r,date=ii[ok],mo=mo,days=days.values,keep=keep)
    pd.DataFrame(rows).to_csv(Q/f'ord_{g}_{m}.csv',index=False,float_format='%.14g')
    print(m,g,len(rows),len(V),len(lab),maxer,flush=True)
    return [m,g,len(V),len(lab),len(orders),pre,maxer,len(r),int(usable.sum()),*np.nanmean(r[usable],0),np.mean(r[usable,0]>r[usable,1])]
if __name__=='__main__':
    rows=f.batch(job)
    if not sys.argv[1:]:
        pd.DataFrame(rows,columns='area gruppo griglia repliche ordini prefissi errore casi completi r1 r2 vince1'.split()).to_csv(P/'repliche.csv',index=False,float_format='%.11g')
