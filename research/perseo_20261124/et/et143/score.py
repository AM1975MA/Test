from evaluate import *
from scipy.stats import spearmanr
methods=['S','G','Gc','L1','EN','ridge','ridgepool','ENpool']
contrasts=[(k,'coin') for k in methods]+[('G','S'),('G','L'),('Gc','G'),('L1','ridge'),('EN','ridge'),('ridgepool','ridge'),('ENpool','EN'),('EN','old')]
def stats(x,t):
    n=t.sum();d=len(t)-n
    correct=.5+.5*np.sign(x-.5)*(2*t-1)
    u=correct[t==1].sum();l=correct[t==0].sum()
    return [int(n),int(d),u,l,.5*(u/n+l/d) if n*d else np.nan,roc_auc_score(t,x) if n*d else np.nan,np.mean((x-t)**2),np.log2(2*np.clip(np.where(t,x,1-x),1e-14,1)).mean()]
def run():
    a=readset().merge(pd.read_csv(D/'policy.csv').drop(columns='old'),on=key,validate='1:1')
    a['coin']=.5
    a=a.drop(columns='positive').merge(pd.read_csv(D/'all_majority.csv'),on=key,how='left')
    rows=[];fixed=[];assoc=[];dim=[];mats=[];mats2=[];best=[]
    for m in markets:
        b=a[a.market==m].copy()
        mat=pd.read_csv(D/(m+'.csv')).values
        assert list(pd.read_csv(D/(m+'.csv'),nrows=0))==labels
        v=b[(b.date>='2024')&b.target.notna()].copy()
        x=mat[((b.date>='2024')&b.target.notna()).values];t=v.target.values
        assert len(t)=={'USA':26,'EU':29,'TR':31}[m]
        for name,g in [('main',v),('cohort',b[(b.date>='2024')&b.positive.notna()]),*v.groupby(v.date.str[:4])]:
            for k in methods+['L','old','freq','coin']:
                rows.append([m,name,k,*stats(g[k].values,g.positive.values if name=='cohort' else g.target.values)])
        out=[]
        for i,k in enumerate(labels):
            measures=stats(x[:,i],t)
            if i>=30:
                j,l=pairs[i-30];delta=[measures[4]-out[j][4],measures[4]-out[l][4]]
            else:delta=[np.nan,np.nan]
            out.append(measures)
            fixed.append([m,k,*measures,*delta,min(delta)])
        a0=np.array(out)
        s=a0[:30,4].argmax();q=a0[30:,4].argmax()+30
        print(m,'ex post',[(labels[j],a0[j].round(3)) for j in [s,q]])
        allx=b.loc[b.date>='2024',cols].values
        ranks=rankdata(allx,axis=0)
        R=np.corrcoef(ranks.T);ev=np.linalg.eigvalsh(R)
        bins=np.floor((ranks-1)*3/len(ranks))
        count=0
        for i,j in pairs:
            ami=adjusted_mutual_info_score(bins[:,i],bins[:,j])
            flag=abs(R[i,j])>=.8 or ami>=.5
            assoc.append([m,cols[i],cols[j],R[i,j],ami,int(flag)])
            count+=flag
        dim.append([m,len(allx),np.linalg.matrix_rank(allx-allx.mean(0)),ev.sum()**2/(ev@ev),count])
        idx=calendar.get_indexer(v.date.str[:7])
        def pack(diff):
            z=np.zeros((34,diff.shape[1]+2))
            z[idx,:2]=np.c_[t,1-t];z[idx,2:]=diff
            return z
        mats.append(pack(.5*np.stack([np.sign(v[k]-.5)-np.sign(v[l]-.5) for k,l in contrasts],1)*(2*t[:,None]-1)))
        mats2.append(pack(.5*np.sign(x-.5)*(2*t[:,None]-1)))
    fields='up dn right_up right_dn BA AUC Brier bits'
    res=save('performance',rows,'market period method '+fields)
    z=save('fixed',fixed,'market model '+fields+' gain1 gain2 gain_best')
    save('redundancy',assoc,'market x y spearman ami flag')
    print(save('dimension',dim,'market months rank effective redundant'))
    print(res.query("period=='main'").round(4).to_string(index=False))
    for arr,names,file in [(mats,[k+'-'+l for k,l in contrasts],'bands'),(mats2,labels,'fixed_bands')]:
        ar=np.array(arr)
        def fn(w):
            den=w@ar[:,:,:2].transpose(1,0,2).reshape(34,6)
            good=(den>0).all(1);den=den[good].reshape(-1,3,2)
            weights=.5*np.einsum('bmc,mtc->bmt',1/den,ar[:,:,:2])*w[good,None,:]
            return np.concatenate([weights[:,j]@ar[j,:,2:] for j in range(3)],axis=1)
        h=boot(143,fn,[m+'_'+n for m in markets for n in names],file)
        print(file,h.groupby('test').agg({'low':'min','high':'max'}).query("low>0 or high<0").head(12))
if __name__=='__main__':run()
