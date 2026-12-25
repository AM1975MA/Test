"""Verifica separata per ogni origine. Equazioni stimate di nuovo su righe individuali."""
from selettore import *
from scipy.stats import spearmanr
d,names,x=source('TR');u,un,y=source('USA')
sec=pd.Index(un).get_indexer('XLK XLF XLE XLV XLI XLY XLP XLU XLB'.split())
ib=list(names).index('IE00B5BMR087');jb=list(un).index('SPY')
fl=pd.read_csv(R/'fold.csv',parse_dates=['piano']);p=np.load(R/'piani.npz')
I=d.get_indexer(fl.piano);beta=p['beta'];kfit=0
rows=[];valid=[];mats={};maturity={};values={};minlag=1000
for h in I:
    # I predittori sono osservabili a h-1, i gruppi entrano interi solo quando maturi.
    ok,xx,_=features(x[h-127:h]);v=u.searchsorted(d[h])
    extra=united(d,h,x,u,v,y,sec,ib,jb,ok)[0];X=np.column_stack([xx,extra])
    mats[h]=(X,ok)
    # Prima di ogni decisione si leggono per la prima volta solo esiti ammessi.
    for j in I[I<=h-26]:
        if j in maturity:continue
        Xj,validj=mats[j]
        z=x[j+21]-x[j];keep=validj&np.isfinite(z)
        if keep.sum()<=10:continue
        yy=rank(z[keep]);t=Xj[keep];scale=np.sqrt(len(t))
        maturity[j]=((t-t.mean(axis=0))/scale,yy/scale)
        if j in values:valid.append((j,[spearmanr(yy,col[keep]).statistic for col in values[j]]))
    record=fl[fl.piano==d[h]].iloc[0]
    assert len(maturity)==record.n_fit and len(valid)==record.n_valid
    if len(maturity)<12:continue
    M=np.vstack([q[0] for q in maturity.values()]);Y=np.concatenate([q[1] for q in maturity.values()])
    assert max(maturity)+21<=h-5
    sol=np.zeros((11,6))
    for k,(s,l) in enumerate(grid):
        n=9+2*s
        sol[:n,k]=np.linalg.solve(M[:,:n].T@M[:,:n]+l*len(maturity)*np.eye(n),M[:,:n].T@Y)
    error=abs(sol-beta[kfit]).max()
    assert error<1e-10
    values[h]=(X@sol).T;kfit+=1
    best=-1 if len(valid)<12 else np.argmax(np.mean([r for j,r in valid],axis=0))
    assert record.scelta==best
    rows.append([d[h],len(maturity),len(valid),h-max(maturity)-21,error,best])
    if best>=0:
        for j,r in valid:
            tr=[t for t in maturity if t+21<=j-5]
            assert len(tr)>=12 and max(tr)+21<j<j+21<h
            minlag=min(minlag,j-max(tr)-21,h-j-21)
pd.DataFrame(rows,columns='origine gruppi_fit gruppi_interni margine errore_coefficienti scelta'.split()).to_csv(R/'verifica_fold.csv',index=False)
out=[]
for h in I[fl.scelta>=0]:
    for j,r in valid:
        if j+21>h-5:continue
        tr=[t for t in maturity if t+21<=j-5]
        out.append([d[h],d[j],d[j+21],len(tr),d[max(tr)+21],j-max(tr)-21,h-j-21,*r])
pd.DataFrame(out,columns='esterna interna esito_interno n_stima fine_stima margine_fit margine_validazione'.split()+['ic'+str(i) for i in range(6)]).to_csv(R/'interni.csv',index=False)
print('origini, test, confronti, minima distanza, errore',kfit,(fl.scelta>=0).sum(),len(out),minlag,max(q[-2] for q in rows))
