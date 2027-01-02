"""Controlli sui segnali e sulle differenze rispetto alle 30 metà autonome."""
from simili import *
def main():
    e=area('TR');bm=int(e['bm']);u,A,j,w,q,av,same,bw=leggi()
    proc=procedura(e)
    ex=pd.read_csv(PV/'contributi.csv').query("modello=='G6B' and ritardo==2").iloc[:3].id.to_numpy()
    amm=~np.isin(np.arange(len(u)),ex)
    y0=np.load('priv6/calcolo.npz')
    mat=np.load(PV/'proxy.npz');mo=e['mo']
    log=[];ri=[];rows=[];reg=[]
    for h,g in enumerate(G):
        for lab in (['tolti','simile','simileC'] if h else ['tolti']):
            k=h if lab=='tolti' else 0
            allow=(A[h-1] if h else np.ones(len(u),bool))&(amm if lab=='tolti' else True)
            b=plans(q[k])['G6B']
            jj,ww,status=proc(j[k],w[k],b[:,0],allow,(j[h],w[h]) if lab=='simile' else None)
            assert allow[jj[ww>0]].all()
            last=set();events=0
            for t in range(len(jj)):
                cur=set()
                for i in np.flatnonzero(status[t]==1):
                    a=j[k,t,i];r=jj[t,i];cur.add((a,r))
                    if (a,r) in last:continue
                    assert allow[r] and not allow[a] and r!=bm and t>=64
                    assert pd.Timestamp(u.listing.iloc[r])<=pd.Timestamp(e['days'][t-1])
                    px=e['op'][t-64:t][:,[a,r]];dv=e['div'][t-63:t][:,[a,r]]
                    assert e['ok'][t-64:t][:,[a,r]].all()
                    x,z=np.log((px[1:]+dv)/px[:-1]).T
                    cor=np.corrcoef(x,z)[0,1];rat=np.sqrt(((x-z)**2).mean())/np.std(x)
                    assert cor>=.90-1.e-10 and rat<=.5+1e-10
                    log.append(dict(paniere=g,prova=lab,data=e['days'][t],ultimo=e['days'][t-1],sorgente=u.symbol.iloc[a],scelto=u.symbol.iloc[r],indice=u.motivo.iloc[r],famiglia=int(e['family'][a]==e['family'][r]),corr=cor,rapporto=rat))
                    events+=1
                last=cur
            for d in [2,1,0]:
                tag=g+'_'+lab+str(d)
                o=mat[tag+'o'];ii=o['id'];t=o['day'].astype(int)-d;buy=o['qty']>0
                ok=(((jj[t]==ii[:,None])&(ww[t]>0)).any(1)&(b[t,0]>0))|((ii==bm)&(b[t,1]>0))
                assert ok[buy].all() and (allow[ii]|(ii==bm)).all()
                reg.append(dict(paniere=g,prova=lab,ritardo=d,acquisti=buy.sum(),fuori_indice=((ii==bm)&~allow[ii]&buy).sum(),fuori_attivo=((ii!=bm)&~allow[ii]&buy).sum(),eventi=events))
    save(log,'ingressi',True);save(reg,'ordini',True)
    check=pd.DataFrame(log)
    for (name,lab),x in check.groupby([np.where(check.paniere=='FULL','TR','media30'),'prova']):
        ri.append(dict(paniere=name,prova=lab,ingressi=len(x),min_corr=x['corr'].min(),max_scarto=x.rapporto.max(),stessa_famiglia=x.famiglia.sum(),sostituti=x.scelto.nunique()))
    save(ri,'controlli_proxy')
    ix=np.random.default_rng(20270102)
    s=dict(mo=mo,rng=((ix.integers(82,size=(4999,14,1))+np.arange(6))%82).reshape(4999,-1)[:,:82])
    vec=[]
    for d in [2,1,0]:
        base=[y0[g+'n'+str(d)+'G6B'] for g in G[1:]]
        for lab in ['simile','simileC','tolti']:
            nav=[mat[g+'_'+lab+str(d)] for g in G[1:]]
            r,v=valuta((base,nav),lab,'media30',d,s)
            r['mediana']=np.median(np.array(nav)[:,-1]);r['minimo']=np.min(np.array(nav)[:,-1])
            r['recupero']=100*r['scarto']/(y0['FULLn'+str(d)+'G6B'][-1]-r['prima'])
            rows.append(r);vec.append(v)
    df=pd.DataFrame(rows);vec=np.array(vec)
    se=vec.std(axis=1,ddof=1);z=np.quantile(np.max(abs((vec-df.pct.to_numpy()[:,None])/se[:,None]),axis=0),.95)
    df['basso']=df.pct-z*se;df['alto']=df.pct+z*se
    save(df,'rispetto_autonomi')
if __name__=='__main__':main()
