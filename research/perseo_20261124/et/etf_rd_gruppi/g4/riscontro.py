"""Controlli sui bersagli di capacità e sulla coerenza delle prove."""
from anticipo import *
def signal(e,m,g):
    a=load(file(e,g,'liq'))['eventi']
    h,j=a[:,:2].T.astype(int);valid=(h+26<len(e['days']))&e['ok'][h-1,j]
    a=a[valid];h,j=h[valid],j[valid]
    px=e['op'][h-1,j];amount=a[:,2];shares=np.floor(amount/px)
    med=np.nan_to_num(e['med'][h,j]);today=.01*med*px
    np.testing.assert_allclose(today,a[:,3])
    def qty(idx):
        f=np.minimum(e['med'][idx,j[:,None]],e['vol'][idx,j[:,None]])
        return np.where((f>0)&e['ok'][idx,j[:,None]],np.floor(.01*f),0.).sum(1)
    prev=qty(h[:,None]+np.arange(-5,0));future=qty(h[:,None]+np.arange(22,27))
    fixed=np.floor(10000/px);days=e['days'][h]
    years=days.astype('datetime64[Y]').astype(int)+1970
    mo=np.searchsorted(e['mo'],h,side='right')-1
    def safe(x,y):return np.divide(x,y,out=np.full(len(y),np.inf),where=y>0)
    fst=np.zeros(len(j),bool);idx=np.flatnonzero(shares>0);fst[idx[np.unique(j[idx],return_index=True)[1]]]=True
    rows=[]
    for name,q,amt,mask in [('tutte',shares,amount,shares>0),('prime',shares,amount,fst),('taglia10',fixed,np.full(len(shares),10000.),fixed>0),('ord22',shares,amount,(shares>0)&MASK['ord22'][mo])]:
        y=future<q
        for kind,sig,score in [('W',amt>today,safe(amt,today)),('cinque',q>5*np.floor(med*.01),safe(q,5*np.floor(med*.01))),('precedenti',q>prev,safe(q,prev))]:
            tp=(mask&sig&y).sum();fp=(mask&sig&~y).sum();fn=(mask&~sig&y).sum();tn=(mask&~sig&~y).sum()
            rows.append(dict(area=m,gruppo=g,campione=name,metodo=kind,n=mask.sum(),difficili=(mask&y).sum(),segnalati=tp+fp,veri=tp,falsi=fp,mancati=fn,negativi=tn,
                precisione=100*tp/(tp+fp) if tp+fp else np.nan,richiamo=100*tp/(tp+fn) if tp+fn else np.nan,auc=auc(score[mask],y[mask])))
    if g!='FULL':return rows,[]
    scores=safe(amount,today);B=4999;rng=np.random.default_rng(41309)
    cap=future*px;need=shares*px
    valid=shares>0
    assert np.array_equal(need>cap,shares>future)
    cap=cap[valid];need=need[valid];years=years[valid];scores=scores[valid]
    ranks=rankdata(scores)
    sim=np.zeros((B,len(cap)))
    for yr in np.unique(years):
        k=years==yr
        sim[:,k]=rng.permuted(np.broadcast_to(cap[k],(B,k.sum())),axis=1)
    v=sim<need
    count=v.sum(1)
    select=(count>0)&(count<len(cap));den=count*(len(cap)-count)
    null=(v[select]@ranks-(count[select]*(count[select]+1)/2))/den[select]
    true=auc(scores,cap<need)
    q=np.quantile(null,[.025,.5,.975]) if len(null) else [np.nan]*3
    return rows,[dict(area=m,osservata=true,validi=len(null),inferiore=q[0],mediana=q[1],superiore=q[2],difficili=int((cap<need).sum()))]
def check():
    read=lambda f:pd.read_csv('g4/'+f+'.csv')
    z=read('attribuzione');a=read('lati');x=read('concentrazione')
    assert len(z)==len(a)==180
    for v,w in [(z.totale,z.senza_tetto+z.effetto_tetto),(z.totale,z.identita+z.esposizione+z.scarto+z.oneri),(a.tetto,a.acquisti+a.vendite),(a.entrambi,z.totale),(a.nessuno,z.senza_tetto)]:
        np.testing.assert_allclose(v,w,atol=1.e-7,rtol=0)
    data=read('verifica_rischio');t=data[(data.campione=='tutte')&(data.metodo=='W')]
    anchor=read('previsione');anchor=anchor[(anchor.limite==.01)&(anchor.inizio==22)&(anchor.periodo=='intero')]
    np.testing.assert_allclose(t[['n','difficili','veri','auc']],anchor[['n','difficili','veri','auc']],atol=1e-8)
    base=pd.read_csv('g3/quadro.csv');u=read('conti')
    ref=u[u.metodo.isin(['Z','W'])].merge(base,on=['area','scenario','metodo'])
    assert len(ref)==24
    for k in ('stallo','triennio','forti','altri69','finale','ord22','ordini'):
        np.testing.assert_allclose(ref[k+'_x'],ref[k+'_y'],rtol=2e-8,atol=2e-8)
    for m in ['TR','USA','EU']:
        for g in G:
            p=load(path(m,g));v=load(U/(m+'_'+g+'_lati.npz'))
            for sc in S:
                for rule in 'WZ':
                    for c in [p[sc+rule],p[sc+rule+'n'],v[sc+rule+'10'],v[sc+rule+'01']]:assert min(c)>0 and c[0]==10000
                if g=='FULL':
                    val=x[(x.area==m)&(x.scenario==sc)].iloc[0];j=list(S).index(sc)
                    vals=[p['d'+str(t)][j,-1] for kind,idx,t,n in p['remove'] if kind==0]
                    ratio=np.array(vals)/p[sc+'Z'][-1]-1
                    np.testing.assert_allclose(np.min(ratio)*100,val.singolo_peggiore,atol=1e-7)
                    assert int((np.array(vals)<p[sc+'W'][-1]-1.e-6).sum())==val.favorevoli
    print('Verifica G4 completata')
if __name__=='__main__':
    data=[];perms=[]
    for m in ('TR','USA','EU'):
        e=area(m)
        for g in G:
            a,b=signal(e,m,g);data.extend(a);perms.extend(b)
    t=pd.DataFrame(data);save(t[t.gruppo=='FULL'],'verifica_rischio');save(perms,'permutazioni');save(t,'rischio_tutti')
    check()
