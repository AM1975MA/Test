"""Seconda implementazione del criterio, contabilità del calo e controlli trasversali."""
from risultati import *
import sys
sys.path.insert(0,str(Path.cwd()/'W10'))
import conto
def nuovo(nav,ix,days,both):
    def dd(a):
        high=np.maximum.accumulate(a,axis=2)
        return (high-a)/high
    growth=(np.log(nav[:,:,-1])-np.log(nav[:,:,0]))*365.2425/days
    dr=growth-growth[0]
    depth=dd(nav)
    m=depth.max(2)
    d=m[0]-m
    risk=m*2+np.linalg.norm(depth,axis=2)/np.sqrt(nav.shape[-1])
    for l,r in zip(ix[:-1],ix[1:]):risk+=dd(nav[:,:,l:r+1]).max(2)/3
    improvement=(risk[0]-risk).sum(1)/8
    score=improvement+np.maximum(-.005,np.minimum(.005,dr.sum(1)/8))
    # Preferenza del primo ammesso a parità di merito.
    result=[]
    for strict in range(1+both):
        choice=0;best=.005 if strict else .003
        for j in range(1,len(nav)):
            if improvement[j]<=0 or score[j]<=best:continue
            if strict:
                if min(dr[j])<-1e-12 or min(d[j])<-1e-12:continue
            elif dr[j].sum()<-.02 or min(d[j])<-.02:continue
            choice=j;best=score[j]
        result.append(choice)
    return result
def attrib(m,g,k,nav,f,days,start):
    op,lo,pc,obs,_,med,div=conto.griglia(m,m=='TR')
    qty=f['qty'];j,ix=np.unique(f['id'],return_inverse=True)
    t=f['day'].astype(int)-start;n=len(nav)-1
    stops=f['stop']==1
    def som(x):return np.bincount(t,x,minlength=n)
    delta=np.zeros((n,len(j)))
    np.add.at(delta,(t,ix),qty)
    after=delta.cumsum(0);before=after-delta
    px=op[start:start+n+1,j]
    carry=before*np.diff(px,axis=0)
    effect=qty*(px[t+1,ix]-f['price'])
    dividends=np.zeros_like(carry) if div is None else after*div[start+1:start+n+1,j]
    cost=som(-f['fee'])
    components=np.column_stack([carry.sum(1),som(effect*~stops),som(effect*stops),cost,dividends.sum(1)])
    er=np.max(np.abs(components.sum(1)-np.diff(nav)))
    assert er<1e-6 and after.min()>=0
    pnl=carry+dividends
    np.add.at(pnl,(t,ix),effect-f['fee'])
    # Tutti gli episodi disgiunti sotto l'ultimo massimo.
    high=np.flatnonzero(nav==np.maximum.accumulate(nav))
    ep=[]
    for a,b in zip(high,np.r_[high[1:],n+1]):
        if b<=a+1:continue
        l=a+nav[a:b].argmin()
        ep.append((100*(nav[l]/nav[a]-1),a,l,b))
    ep.sort()
    rows=[];names=[];gd=[]
    for r,(dd,a,l,b) in enumerate(ep[:5]):
        scale=100/nav[a]
        cc=components[a:l].sum(0)*scale
        per=pnl[a:l].sum(0)*scale
        assert abs(cc.sum()-dd)<1e-7 and abs(per.sum()-dd)<1e-7
        worst=np.argsort(np.diff(nav[a:l+1]))
        wd=np.diff(nav[a:l+1])[worst]*scale
        di=lambda h:str(days[h])[:10] if h<=n else ''
        ss=(t>=a)&(t<l)
        rows.append([m,g,k,r+1,dd,di(a),di(l),di(b),l-a,min(b,n)-a,l-a if b>n else b-l,
              *cc,ss.sum(),(ss&stops).sum(),wd[0],wd[:3].sum(),wd[:5].sum(),per.min()])
        if g=='FULL' and r==0:
            for jx in np.argsort(per):
                if abs(per[jx])>1.e-10:names.append([m,k,conto.carica(m)['tickers'][j[jx]],per[jx]])
            for it in worst[:5]:
                h=a+it
                gd.append([m,k,di(h),di(h+1),100*(nav[h+1]/nav[h]-1),*(components[h]*scale)])
    return rows,names,gd,er
def controllo():
    conf=pd.read_csv(q/'controlli.csv');a=pd.read_csv(q/'conti.csv');b=pd.read_csv(q/'contiB.csv')
    assert len(conf)==len(a)==len(b)==93 and a.distacco.min()>=18
    print('Replica W28',conf.conti.sum(),conf.ordini.sum(),'Ridge distacco minimo',conf.distacco.min(),'S11 errore massimo',conf.erroreS11.max())
    print('Ordini interni ed esterni incluse 2 repliche BP in B',a.ord_int.sum()+b.ord_int.sum(),a.ord_est.sum()+b.ord_est.sum(),
       'errore massimo saldi',max(a.errore.max(),b.errore.max()),'distacco',a.distacco.min())
    fit=pd.read_csv('W23/privato/fit.csv').query("fonte=='I'")
    assert (fit.ultimo_target.str[:7]<fit.mese).all()
    print('Date stop pregresse',len(fit))
    rs=[];parts=[];worst=[];error=0.;decisions=0;diff=0;balances=[]
    for m in areas:
        with np.load(q/f'seg_FULL_{m}.npz') as ar:
            mo=ar['mo'];dates=pd.DatetimeIndex(ar['dates']);keep=ar['keep'];st=mo[48]
        for j in range(1,16):
            with np.load(q/f'seg_{j:02d}A_{m}.npz') as left,np.load(q/f'seg_{j:02d}B_{m}.npz') as right:
                assert (left['keep']^right['keep']).all()
        for g in groups:
            with np.load(q/f'run_{g}_{m}.npz') as x,np.load(q/f'b_{g}_{m}.npz') as y:
                for ar,both in [(x,True),(y,False)]:
                    hist=ar['iv'];choices=ar['choices']
                    for i in range(48,82):
                        u,v=mo[i-19],mo[i-1]
                        assert v<mo[i] and mo[i]-v>=18
                        obs=hist[:,:,u-mo[27]:v-mo[27]+1].copy()
                        sel=nuovo(obs,mo[i-19:i:6]-u,(dates[v]-dates[u]).days,both)
                        np.testing.assert_array_equal(sel,np.atleast_1d(choices[i-48]))
                        decisions+=len(sel)
                allv=unisci(x['v'],y['v'])
                for i,k in enumerate(labels):
                    ar=y if k in extra else x
                    rec,names,gd,er=attrib(m,g,k,allv[i,0],ar[k+'_base'],dates[st:],st)
                    error=max(error,er);rs+=rec;parts+=names;worst+=gd
                    balances.append([m,g,k,rec[0][4]])
        print(m,'ok',flush=True)
    assert decisions==9486
    print('Scelte ricalcolate',decisions,'errore attribuzione',error)
    cols='area gruppo metodo ordine maxDD picco minimo recupero fino_minimo durata_osservata dal_minimo'.split()
    vals='detenuto ordinari stop_effetto spese dividendi'.split()
    tab=pd.DataFrame(rs,columns=cols+vals+'ordini stop giorno1 giorni3 giorni5 peggior_titolo'.split())
    tab.loc[tab.recupero=='','dal_minimo']=np.nan
    write('privato/episodi',tab)
    write('episodi',tab[(tab.gruppo=='FULL')&(tab.ordine==1)])
    write('privato/titoli',pd.DataFrame(parts,columns='area metodo ticker pp'.split()))
    write('privato/giorni',pd.DataFrame(worst,columns='area metodo inizio fine rendimento'.split()+vals))
    det=pd.read_csv(q/'dettaglio.csv').query("scenario=='base'")
    t=det.merge(pd.DataFrame(balances,columns='area gruppo metodo calo'.split()),validate='one_to_one')
    assert len(t)==3441
    np.testing.assert_allclose(t.maxDD,t.calo,atol=1.e-7)
    # Confronto indipendente col riepilogo di W28.
    z=pd.read_csv('W28/est_risultati.csv').query("metodo=='BP' and scenario=='base' and ambito=='catalogo'").set_index('area')
    xx=det.query("metodo=='BP' and gruppo=='FULL'").set_index('area')
    for key in ['CAGR','maxDD','saldo','Sharpe','Sortino','anno24','anno25','anno26','CAGR24_25','ordini','costi']:
        np.testing.assert_allclose(xx.loc[areas,key],z.loc[areas,key],rtol=1.e-8)
    print('Riconciliazione cataloghi e 90 panieri completata')
if __name__=='__main__':controllo()
