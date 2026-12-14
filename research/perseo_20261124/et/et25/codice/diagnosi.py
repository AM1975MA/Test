"""Verifica della velocità del cambio di A nel 7→8 ed errore residuo di L."""
from punteggi import *
def moments(j,mo,k,n):
    idx=j[k]*T+mo[k]
    num=np.bincount(idx,minlength=n*T)
    def month(v):
        loss=np.bincount(idx,v,minlength=n*T)
        return np.nanmean((loss/np.where(num>0,num,np.nan)).reshape(n,T),axis=0)
    return month
def main():
    episodes=[];details=[];changes=[];regions=[]
    for m in MK:
        a,ix,X=dati25(m);d,names,cl,op=dati(m)
        mo=a['mo'][ix];j=a['j'][ix];i=a['i'][ix];n=len(names)
        for mode in ['singolo','comune']:
            f=pred(m,21,mode)
            y=a['r21'][ix]
            take=np.isfinite(y+f[:,0,0])
            month=moments(j,mo,take,n)
            b=f[take,MOD.index('L')].astype(float)
            g=f[take,MOD.index('G')].astype(float)
            u=targets(y[take])
            diff=g-b
            flip=(g[:,0]>.5)!=(b[:,0]>.5)
            right=(g[:,0]>.5)==u[:,0]
            for k,metric in enumerate(MET[:3]):
                v=month((2*diff*(u-b))[:,k])
                w=month((diff**2)[:,k])
                gain=month(((u-b)**2-(u-g)**2)[:,k])
                np.testing.assert_allclose(v-w,gain,atol=2.e-15)
                changes.append([m,mode,metric,v.mean(),w.mean(),gain.mean(),len(g),flip.sum(),(flip&right).sum()])
            if mode!='singolo':continue
            for tr in (78,88):
                which0=((a['prev'][ix]==tr//10)&(a['state'][ix]==8))[take]
                ids=ix[take][which0]
                speed=(X[ids,10]-X[ids,13])/3
                if tr==78:assert (speed>0).all()
                tab=pd.DataFrame(dict(market=m,ticker=names[a['j'][ids]],date=d[a['i'][ids]],seq=tr,vel_A=speed,
                    prima=a['past'][ids],r21=y[take][which0],rialzo=u[which0,0],
                    residuo_r=u[which0,1]-b[which0,1],residuo_p=u[which0,0]-b[which0,0]))
                episodes.append(tab)
                for name,sub in tab.groupby('ticker'):
                    v=sub.vel_A.values
                    def corr(col):
                        z=sub[col].values
                        if len(v)<20 or np.ptp(v)==0 or np.ptp(z)==0:return np.nan
                        return np.corrcoef(v,z)[0,1]
                    fields=['prima','r21','rialzo','residuo_r','residuo_p']
                    details.append([m,name,tr,len(sub),*sub[fields].mean(),*[corr(col) for col in fields]])
                print(m,tr,len(tab))
        del a,X
    cols=['prima','r21','rialzo','residuo_r','residuo_p']
    cs=['corr_'+key for key in cols]
    t=pd.DataFrame(details,columns=['market','ticker','seq','n']+cols+cs)
    ep=pd.concat(episodes,ignore_index=True)
    assert (ep.seq==78).sum()==43151
    for m in MK:
        a0=t[(t.market==m)&(t.seq==78)].set_index('ticker')
        b0=t[(t.market==m)&(t.seq==88)].set_index('ticker')
        iz=a0.index.intersection(b0.index)
        iz=iz[(a0.loc[iz,'n']>=20)&(b0.loc[iz,'n']>=20)]
        for seq,tb in [(78,a0),(88,b0)]:
            v=ep.query('market==@m and seq==@seq')
            regions.append([m,seq,len(v),len(tb),int((tb.n>=20).sum()),*v[cols].mean(),*tb[cs].mean(),len(iz),
                        *tb.loc[iz,cs].mean(),*tb.loc[iz,cols].mean()])
    salva(pd.DataFrame(changes,columns='market modo metrica orientamento dimensione delta n cambi cambi_giusti'.split()),'correzioni.csv')
    salva(t,'velocita_etf.csv.gz')
    salva(pd.DataFrame(regions,columns=['market','seq','n','serie','serie20']+cols+cs+['comuni20']+['pari_'+f for f in cs+cols]),'velocita.csv')
    ep[ep.seq==78].to_csv(DEST/'episodi78.csv.gz',index=False,float_format='%.10g',compression={'method':'gzip','mtime':0})
if __name__=='__main__':main()
