"""Disponibilità W17 e riconciliazione del divario per ETF con gli ordini PR6."""
from quando import *
def leggi():
    u=pd.read_csv('tmp8/data/W17/privato/universo.csv').query("market=='TR'").set_index("ticker").loc[np.load('tmp8/data/conto_TR/assi.npz')['names']]
    n=len(u);A=u[G[1:]].to_numpy(bool).T
    assert (A[::2]^A[1::2]).all() and (A.sum(0)==15).all()
    assert u.groupby('gruppo17')[G[1:]].nunique().max().max()==1
    z=np.load('sim13r/TR_piani.npz')
    j,w,q=[np.stack([z[g+'_Z_'+k] for g in G]) for k in ['ids','w','q']]
    assert (j[w>0]<n).all()
    av=np.pad(A,((0,0),(0,2)))[np.arange(30)[:,None,None],j[0]]
    valid=np.pad(A,((0,0),(0,2)))[np.arange(30)[:,None,None],j[1:]]
    assert valid[w[1:]>0].all()
    b=q[:,:,1];s=q.sum(2);adj=np.where(b==.25,0,np.minimum(b*1.5,s))
    bw=w*(s-adj)[:,:,None]
    same=(((j[0][None,:,:,None]==j[1:,:,None,:])&(w[1:,:,None,:]>0))).any(3)&(w[0]>0)[None,:,:]
    assert not (same&~av).any()
    return u,A,j,w,q,av,same,bw
def contabilita(o,y,e,p,n):
    ii,idx=np.unique(o['id'],return_inverse=True)
    t=o['day'];q=o['qty'];d=np.zeros((len(y),len(ii)))
    np.add.at(d,(t,idx),q)
    pos=d.cumsum(0)[:-1];assert pos.min()>=0
    op=e['op'][:,ii];c=pos*(np.diff(op,axis=0)+e['div'][1:,ii])
    np.add.at(c,(t,idx),q*(op[t,idx]-o['price'])-o['fee'])
    err=abs(c.sum(1)-np.diff(y)).max();assert err<1.e-7
    coef=np.divide(np.diff(np.log(y)),np.diff(y),out=1/y[:-1],where=np.diff(y)!=0)
    a=np.zeros((82,n))
    a[:,ii]=np.add.reduceat(coef[:,None]*c,p[:-1],axis=0)
    np.testing.assert_allclose(a.sum(1),np.diff(np.log(y[p])),atol=1.e-10)
    return a,err,ii
def go():
    u,A,j,w,q,av,same,bw=leggi();n=len(u)
    e=dict(np.load('sim8/TR_mercato.npz'));bm=int(e['bm']);p=e['mo']
    z=np.load('priv6/calcolo.npz');assert np.array_equal(p,z['mo'])
    r=[];m=[];attr=[];top=[];check=[];comp=[];summ=[]
    for d in [2,1,0]:
        k=len(e['days'])-1-d
        wt=bw[0,:k]
        weight=wt.sum();sel=wt>0
        den=(wt*av[:,:k]).sum()
        assert abs(den-15*weight)<1e-8
        good=(wt*same[:,:k]).sum()/den
        voting=same[:,:k].sum(0)
        r.append(dict(ritardo=d,lista=n,famiglie=u.gruppo17.nunique(),minimo=A.sum(1).min(),massimo=A.sum(1).max(),nomi=np.unique(j[0,:k][sel]).size,sedute_attive=sel.any(1).sum(),posti=sel.sum(),peso_ammesso=100*den/(30*weight),conferma_posizioni=100*same[:,:k][...,sel].sum()/(sel.sum()*15),conferma_peso=100*good,sostituito=50*(1-good),mantenuto=50*good,peso_con_maggioranza=100*wt[voting>=8].sum()/weight))
        for model in ['G6B','RQK']:
            key='n'+str(d)+model;arg=dict(ritardo=d,modello=model);f=z['FULL'+key][-1];att=[];flags=[]
            for h,g in enumerate(G):
                y=z[g+key];o=z[g+key+'o'];a,err,ii=contabilita(o,y,e,p,n)
                non=ii[~A[h-1,ii]] if h else []
                assert set(non)<={bm},(g,non)
                if h==0:full=a
                else:att.append((full-a)*(f-y[-1])/np.log(f/y[-1]))
                flags.append(len(non));check.append(dict(**arg,paniere=g,errore=err,nomi=len(ii),indice_fuori=len(non)))
            v=np.mean(att,axis=0)
            tot=v.sum(0);ind=np.argsort(-tot)
            t=pd.read_csv(OUT/'mesi.csv').query("modello==@model and ritardo==@d")
            np.testing.assert_allclose(t.contributo.to_numpy(),v.sum(1),atol=1e-7)
            summ.append(dict(**arg,indice_oltre=sum(flags),euro_indice=tot[bm],primo=tot[ind[0]],primi3=tot[ind[:3]].sum(),primi5=tot[ind[:5]].sum(),totale=tot.sum(),positivi=(tot>1.e-7).sum(),negativi=(tot<-1.e-7).sum(),resto=tot.sum()-tot[ind[:3]].sum()))
            for ix in ind:
                if abs(tot[ix])>1.e-7:attr.append(dict(**arg,id=ix,isin=u.index[ix],simbolo=u.symbol.iloc[ix],indice=u.motivo.iloc[ix],contributo=tot[ix],mesi=(abs(v[:,ix])>1.e-8).sum(),previsto=int(ix in j[0,:k][sel])))
            for b in np.argsort(-v.sum(1))[:3]:
                for ix in np.argsort(-v[b])[:3]:
                    top.append(dict(**arg,mese=t.mese.iloc[b],id=ix,simbolo=u.symbol.iloc[ix],indice=u.motivo.iloc[ix],euro=v[b,ix],presenza_completo=full[b,ix],v_ammesso=np.mean(np.array(att)[A[:,ix],b,ix])))
    save(r,'presenza');save(summ,'concentrazione');save(check,'audit',True);save(attr,'contributi',True);save(top,'nomi',True)
if __name__=='__main__':go()
