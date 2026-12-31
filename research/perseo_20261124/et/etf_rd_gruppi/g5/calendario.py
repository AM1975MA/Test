"""G5G. I panieri condividono il calendario e parte del rischio."""
from contabilita import *
def main():
    sv=[];events=[];bands0=[];corr=[]
    for m in AREAS:
        with np.load(f'sim8/{m}_mercato.npz') as e:
            mo=e['mo'];dates=e['days'][mo[:-1]].astype('datetime64[M]').astype(str)
        data=[]
        for g in G:
            with np.load(T/f'{m}_{g}_G5E.npz') as v:
                x=np.stack([monthly(v[s+'I150'],mo)-monthly(v[s+'Z'],mo) for s in S])
                for i,s in enumerate(S):
                    np.testing.assert_allclose(x[i].sum(),np.log(v[s+'I150'][-1]/v[s+'Z'][-1]),atol=1.e-10)
            data.append(x)
        mat=np.array(data);means=[]
        for i,s in enumerate(S):
            A=mat[:,i,:];key=dict(area=m,scenario=s);Z=A[0];Y=A[1:]
            means.append(Y.mean(0));ok=Y.std(1)>1.e-10
            C=np.corrcoef(Y[ok]);vals=np.linalg.eigvalsh(C);ids=np.flatnonzero(ok)
            pairs=[np.corrcoef(Y[j],Y[j+1])[0,1] for j in range(0,30,2) if ok[j] and ok[j+1]]
            r=C[np.triu_indices(len(C),1)]
            corr.append(dict(**key,costanti=(~ok).sum(),coppie=len(r),media=r.mean(),complementari=len(pairs),mediana_complementari=np.median(pairs),pc1=100*vals[-1]/vals.sum(),rango=vals.sum()**2/(vals@vals)))
            idx=np.arange(82)
            M={k:MASK[k] for k in ('intero','ord22','forti','altri69','triennio','prima24','fino25','a2026')}
            M['fino24']=idx<60
            for y in range(7):M['senza'+str(2020+y)]=~MASK['a'+str(2020+y)]
            for per,mask in M.items():
                a=A[:,mask];top=np.argsort(a[0])[-3:];total=a.sum(1)
                no=total-a[:,top].sum(1);ind=np.sort(a,axis=1)[:,:-3].sum(1)
                np.testing.assert_allclose(no[0],ind[0],atol=1.e-12)
                sv.append(dict(**key,periodo=per,mesi=mask.sum(),rel=100*np.expm1(total[0]),rel_senza3=100*np.expm1(no[0]),
                    positivi=(total[1:]>1.e-9).sum(),mediana=100*np.expm1(np.median(total[1:])),comuni=(no[1:]>1.e-9).sum(),mediana_comuni=100*np.expm1(np.median(no[1:])),
                    singoli=(ind[1:]>1.e-9).sum(),mediana_singoli=100*np.expm1(np.median(ind[1:])),mesi_tolti=' '.join(dates[mask][top])))
            for j in idx:events.append(dict(**key,mese=dates[j],log=Z[j]*100,media=Y[:,j].mean()*100,mediana=np.median(Y[:,j])*100,positivi=(Y[:,j]>1.e-9).sum()))
        for B in (6,3,12):
            b=bands(10000*np.column_stack(means),B)
            for i,s in enumerate(S):
                bands0.append(dict(area=m,scenario=s,blocco=B,media=b[0][i],inf=b[1][i],sup=b[2][i],p=b[3][i]))
    a=write5(sv,'date');write5(events,'mensili',True);write5(corr,'dipendenza');write5(bands0,'bandeG')
    x=pd.read_csv('g5/panieriE.csv');x=x[x.regola=='I150'].merge(a[a.periodo=='intero'],on=['area','scenario']);assert len(x)==12
    np.testing.assert_array_equal(x.positivi,x.migliori)
if __name__=='__main__':main()
