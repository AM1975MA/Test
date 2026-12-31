"""Diagnosi del passaggio alle singole linee. Segnali e titolari invariati."""
from analisi import *
from dati import data
def stats(m):
    e,f,_=data(m);d=read(m,'FULL');sel=parts(m,d)
    div=e['div'].cumsum(0);op=e['op'];ok=e['ok']
    X=d['X'];hh=d['h'];k=d['K']
    p=d['pred0'];j=np.arange(len(hh))
    valid=np.arange(12)[None,:]<k[:,None]
    def best(x):return np.where(valid,x,-np.inf).argmax(1)
    mom=best(X[:,:,3]);rep=X[:,:,31].astype(int)
    old=np.roll(rep[j,mom],1)
    with np.load(P/(m+'_mappa.npz')) as w:lab=w['labels'];ids=w['ids']
    prev=lab[j,f[old]];use=d['use0']&(hh+7<len(e['days']))
    replace=(prev<0)|(np.roll(k,1)==0)|~ok[hh-1,old]
    old=np.where(replace,rep[j,mom],old)
    prev=np.where(replace,mom,prev)
    u=j[use];t=hh[use];a=old[u];cur=prev[u]
    rows=[]
    for lag in (1,2):
        t0=t+lag;t1=t0+5
        R=(op[t1]+div[t1]-div[t0])/op[t0]-1
        R=np.where(ok[t1]&ok[t0],R,0.)
        lines=np.take_along_axis(R,rep[u],axis=1);ix=np.arange(len(u))
        group=d['Y'][u,:,lag-1]
        for q,name in [(0,'B'),(1,'G')]:
            choice=best(p[:,:,q])[u];swap=choice!=cur
            newgap=np.where(swap,lines[ix,choice]-group[ix,choice],0.)
            oldgap=np.where(swap,R[ix,a]-group[ix,cur],0.)
            base=group[ix,choice]-group[ix,cur];inst=base+newgap-oldgap
            # Mediana delle famiglie al posto della media, senza ristima.
            med=[]
            for ii,z in enumerate(u):
                def center(g):
                    members=ids[z,lab[z]==g]
                    r=R[ii,members]
                    assert abs(r.mean()-group[ii,g])<1e-10
                    return np.median(r)
                med.append(center(choice[ii])-center(cur[ii]))
            A=rank(p[u,:,q],valid[u])
            ic=(A*rank(lines,valid[u])).sum(1)/k[u]
            ic_full=(A*rank(group,valid[u])).sum(1)/k[u]
            for key,mask in sel.items():
                if key not in ['intero','2022-24','ordinari22','forti13']:continue
                v=mask[u]
                def pb(r):return np.asarray(r)[v].mean()*1e4
                delta=np.c_[base,inst,newgap-oldgap,ic_full-ic][v]
                l,r,pr=simband(delta)
                rows.append(dict(area=m,ritardo=lag,modello=name,periodo=key,n=v.sum(),cambi=swap[v].sum(),
                    ic_gruppi=ic_full[v].mean(),ic_linee=ic[v].mean(),gruppo=pb(base),gruppo_inf=l[0]*1e4,gruppo_sup=r[0]*1e4,
                    mediana=pb(med),nuovo_etf_meno_gruppo=pb(newgap),titolare_meno_gruppo=pb(oldgap),
                    linee=pb(inst),linee_inf=l[1]*1e4,linee_sup=r[1]*1e4,diff_inf=l[2]*1e4,diff_sup=r[2]*1e4,
                    gruppo_senza3=1e4*np.sort(base[v])[:-3].mean(),linee_senza3=1e4*np.sort(inst[v])[:-3].mean()))
    return rows
if __name__=='__main__':save(sum((stats(m) for m in ['TR','USA','EU']),[]),'rappresentante')
