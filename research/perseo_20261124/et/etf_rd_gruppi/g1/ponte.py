"""Dal rango al cambio, senza costruire un nuovo portafoglio."""
from analisi import *
from dati import data
def diagnostics(m):
    e,f,_=data(m);d=read(m,'FULL');sel=parts(m,d)
    div=e['div'].cumsum(0);op=e['op']
    X=d['X'];hh=d['h'];k=d['K']
    p=d['pred0'];j=np.arange(len(hh))
    valid=np.arange(12)[None,:]<k[:,None]
    def best(x):return np.where(valid,x,-np.inf).argmax(1)
    mom=best(X[:,:,3]);rep=X[:,:,31].astype(int)
    old=np.roll(rep[j,mom],1)
    with np.load(P/(m+'_mappa.npz')) as w:lab=w['labels']
    prev=lab[j,f[old]];use=d['use0']&(hh+7<len(e['days']))
    replace=(prev<0)|(np.roll(k,1)==0)|~e['ok'][hh-1,old]
    old=np.where(replace,rep[j,mom],old)
    prev=np.where(replace,mom,prev)
    u=j[use];t=hh[use];a=old[u];cur=prev[u]
    rows=[];ci=[]
    for q,name in [(0,'B'),(1,'G')]:
        choice=best(p[:,:,q])[u];low=best(-p[:,:,q])[u]
        b=np.where(choice==cur,a,rep[u,choice])
        for lag in (1,2):
            t0=t+lag;t1=t0+5
            def rr(ticker):
                return (op[t1,ticker]+div[t1,ticker]-div[t0,ticker])/op[t0,ticker]-1
            r=d['Y'][:,:,lag-1]
            y=r[u,choice];base=r[u].sum(1)/k[u];inc=r[u,cur]
            grp=(y-inc)*1e4
            avail=e['ok'][t0,a]&e['ok'][t1,a]&e['ok'][t0,b]&e['ok'][t1,b]
            inst=np.where(avail,1e4*(rr(b)-rr(a)),0)
            for L in ['c','s']:
                sc=L+str(lag)
                with np.load(P/(m+'_'+sc+'_pnl.npz')) as z:
                    assert np.array_equal(t,z['t'])
                    pnl=z['pnl'];trade=z['trade'][:,4+q];cost=z['costs'][:,4+q];net=pnl[:,4+q]
                blocks=np.c_[grp,inst-grp,np.where(trade,0,-inst),net+cost-np.where(trade,inst,0),-cost]
                np.testing.assert_allclose(blocks.sum(1),net,rtol=0,atol=1.e-9)
                for key in ['intero','2022-24']+(['ordinari22','forti13'] if m=='TR' else []):
                    v=sel[key][u];means=blocks[v].mean(0)
                    rows.append(dict(area=m,periodo=key,scenario=sc,stima=name,n=v.sum(),primo_media=1e4*(y-base)[v].mean(),
                       ultimo_media=1e4*(r[u,low]-base)[v].mean(),titolare_media=1e4*(inc-base)[v].mean(),
                       primo_batte_media=(y>base)[v].mean(),primo_batte_titolare=(y>inc)[v].mean(),
                       gruppo=means[0],passaggio_etf=means[1],vincoli=means[2],quantita=means[3],commissioni=means[4],
                       netto=net[v].mean(),senza_dato=(~avail[v]).sum()))
                    if name=='G':
                        delta=pnl[v,5,None]-pnl[v,:5]
                        l,r1,pp=simband(delta)
                        for i,c in enumerate('HCVM'+'B'):
                            ci.append(dict(area=m,periodo=key,scenario=sc,riferimento=c,n=v.sum(),
                                 netto=delta[:,i].mean(),inf=l[i],sup=r1[i],p=pp[i]))
    return rows,ci
def ablation():
    res=[]
    for m in ['TR','USA','EU']:
        for g in groups:
            d=read(m,g);masks=parts(m,d)
            for c,hor in enumerate(['5c1','5c2','21c1']):
                for key in ['intero','2022-24']+(['ordinari22','forti13'] if m=='TR' else []):
                    u=d['use'+str(c)]&masks[key]
                    if not u.any():continue
                    a=d['ic'+str(c)][u].mean(0);b=d['mse'+str(c)][u].mean(0)
                    for j in range(10):
                        res.append(dict(area=m,paniere=g,orizzonte=hor,periodo=key,blocco=j+1,n=u.sum(),
                          aggiunto=a[2+j]-a[0],omesso=a[1]-a[12+j],err_aggiunto=b[0]-b[2+j],err_omesso=b[12+j]-b[1]))
    df=pd.DataFrame(res)
    rows=[]
    for key,g in df.groupby(['area','orizzonte','periodo','blocco']):
        t=g[g.paniere=='FULL'].iloc[0];b=g[g.paniere!='FULL']
        rows.append(dict(zip(['area','orizzonte','periodo','blocco'],key))|dict(n=t.n,aggiunto=t.aggiunto,omesso=t.omesso,
          mse_aggiunto=t.err_aggiunto,mse_omesso=t.err_omesso,meta=len(b),migliora=(b.aggiunto>0).sum(),
          utile=(b.omesso>0).sum(),concorde=((b.aggiunto>0)&(b.omesso>0)&(b.err_aggiunto>0)&(b.err_omesso>0)).sum()))
    save(rows,'famiglie')
if __name__=='__main__':
    a=[];b=[]
    for m in ['TR','USA','EU']:
        x,y=diagnostics(m);a+=x;b+=y
    save(a,'ponte');save(b,'bande_cambi');ablation()
