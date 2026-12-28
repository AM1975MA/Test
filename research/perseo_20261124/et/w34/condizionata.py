"""Diagnosi sui soli attraversamenti. Separare il rischio di un calo dalla sua evoluzione."""
from regole34 import *
def auc(score,y):
    n=y.sum();n0=len(y)-n
    if n==0 or n0==0:return np.nan
    ranks=pd.Series(score).rank().values
    return (ranks[y==1].sum()-n*(n+1)*.5)/(n*n0)
def job(m):
    _,ap=prev.loadmarket(m);rows=[]
    for g in gruppi:
        with np.load(q/f'run_{g}_{m}.npz') as u:
            end=u['mo'][-1];ids=u['ids'];w=u['pesi'][1]
        with np.load(q/f'stime_{g}_{m}.npz') as a:
            ix=a['ix'];f=a['f'];null=a['null']
        row,col=np.nonzero((ix[:,None]+10<=end)&(w[ix]>0)&np.isfinite(f[:,:,2]))
        t=ix[row];l=ids[t,col]
        path=ap[t[:,None]+np.arange(11),l[:,None]]
        y=outcomes(path.T);pre=f[row,col];bench=null[row,col]
        valid=np.isfinite(y[:,6]);dist=np.zeros(len(t),bool);last={}
        # Distanziamento basato sul solo calendario delle revisioni, prima di leggere l'esito.
        for j,(day,k) in enumerate(zip(t,l)):
            if day>=last.get(k,0):dist[j]=True;last[k]=day+10
        cond=pre[:,6]/np.maximum(pre[:,5]+pre[:,6],1.e-12)
        cond=np.where(pre[:,5]+pre[:,6]>1.e-12,cond,1-bench[:,2])
        for tag,test in [('revisioni',valid),('distanziate',valid&dist)]:
            for label,flag,ss,bb,out in [('calo',test,pre[:,0],bench[:,0],y[:,0]),
               ('diretta',test&(y[:,0]==1),cond,1-bench[:,2],y[:,6]),
               ('condizionata',test&(y[:,0]==1),1-pre[:,2],1-bench[:,2],y[:,6]),
               ('persistente',test,pre[:,6],bench[:,6],y[:,6]),
               ('temporanea',test,pre[:,5],bench[:,5],y[:,5])]:
                a=out[flag];score=ss[flag];base=bb[flag]
                brier=np.mean((score-a)**2);naive=np.mean((base-a)**2)
                rows.append([m,g,tag,label,len(a),int(a.sum()),score.mean(),a.mean(),auc(score,a),brier,naive,int(brier<naive)])
    return rows
if __name__=='__main__':
    rows=sum([job(m) for m in aree],[])
    save('condizionata',pd.DataFrame(rows,columns='area gruppo griglia modello casi eventi previsione osservata AUC Brier media batte_media'.split()))
