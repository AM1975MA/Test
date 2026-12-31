from base import *
assert (P/'rumore.ok').exists() and (P/'replica.ok').exists()
def parameters(r,starts,proxies):
    # Proiezione giornaliera sui tre riferimenti. Una regressione per mese e linea.
    z=np.full((len(starts),r.shape[1],3),np.nan)
    for k,s in enumerate(starts):
        w=r[s-125:s+1]
        a=w[:,proxies]
        v=np.isfinite(w)&np.isfinite(a).all(1)[:,None]
        ids=np.where(v.sum(0)>=100)[0]
        if len(ids)==0:continue
        X=np.where(v[:,ids].T[:,:,None],np.column_stack([np.ones(len(w)),a]),0.)
        Y=np.where(v[:,ids].T,w[:,ids].T,0.)
        q=X.transpose(0,2,1);mat=q@X
        ok=np.linalg.matrix_rank(mat)==4
        if ok.any():z[k,ids[ok]]=np.linalg.solve(mat[ok],(q@Y[:,:,None])[ok])[:,1:,0]
    return z
def prepare(m):
    d=loadarea(m);idx=d['days'];ul=d['ul'];o=d['o'];c=d['c']
    r=ratio(c+d['div'],sposta(c,1))
    refs=['SPY','IEF','GLD'] if m=='USA' else ['EXSA.DE','XGLE.DE','XAD5.DE']
    jj=[ul.symbol.tolist().index(x) for x in refs]
    a=pd.read_parquet('privati/'+m+'_storico.parquet')
    assert (a.adv>=1e6).all() and (a.stima<=a.t).all() and not a.duplicated(['t','j']).any()
    np.testing.assert_array_equal(idx[a.t],a.data)
    tt=np.arange(a.t.min(),a.t.max()+1);t=a.t.to_numpy()-tt[0]
    cols,j=np.unique(a.j,return_inverse=True)
    adv=grid(a,'adv',t,j)
    keep=clones(r[:,cols],tt,np.isfinite(adv),adv)
    a['puro']=keep[t,j];a['comune']=d['other'][a.j]
    a['jref']=a.j.isin(jj)
    s,ii=np.unique(a.stima,return_inverse=True)
    beta=parameters(r,s,jj)
    for k in range(3):a['b'+str(k)]=beta[ii,a.j,k]
    cash=d['div'].cumsum(0)
    rel=ratio(sposta(o[:,jj],-1),c[:,jj])
    z=stress(r[:,jj[0]])
    # Rendimento semplice del riferimento fra gli estremi, inclusi i dividendi maturati.
    z['ritorno']=ratio(c[:,jj[0]]+cash[:,jj[0]]-sposta(cash[:,jj[0]],504),sposta(c[:,jj[0]],504))
    z['ribasso']=(z.ritorno<0).astype(float).where(z.ritorno.notna())
    z['allerta']=z.alta*z.ribasso
    z.index=idx
    for h in (5,21):
        u=ratio(sposta(o,-1-h)+sposta(cash,-1-h)-sposta(cash,-1),sposta(o,-1))
        np.testing.assert_allclose(u[a.t,a.j],a['y'+str(h)],atol=1.e-12,equal_nan=True)
        for k,pos in enumerate(jj):z['r'+str(k)+'_'+str(h)]=u[:,pos]
        z['fine'+str(h)]=pd.Series(idx,index=idx).shift(-1-h)
    for cut in [s[len(s)//3],s[2*len(s)//3],s[-1]]:
        pick=(tt<=cut)&(tt>=cut-30)
        ck=clones(r[:cut+1,cols],tt[pick],np.isfinite(adv[pick]),adv[pick])
        np.testing.assert_array_equal(ck,keep[pick])
        np.testing.assert_allclose(parameters(r[:cut+1],[cut],jj)[0],beta[np.searchsorted(s,cut)],equal_nan=True)
        b=stress(r[:cut+1,jj[0]])
        np.testing.assert_allclose(b.alta,z.alta.iloc[:cut+1],equal_nan=True)
    a.to_parquet(Q/(m+'_x5.parquet'),index=False,compression='zstd')
    z.to_parquet(Q/(m+'_fattori.parquet'),compression='zstd')
    good=np.isfinite(adv)
    xx=pd.DataFrame(r[:,cols]).rolling(63).std().to_numpy()[tt]
    ready=good&np.isfinite(xx)&(xx>0)
    return dict(area=m,inizio=idx[tt[0]].date(),fine=idx[tt[-1]].date(),righe=len(a),insufficienti=good.sum()-ready.sum(),
       rimossi=ready.sum()-keep.sum(),tenuti=keep.sum(),giorni_10=(keep.sum(1)>=10).sum(),
       mediana=np.median(keep.sum(1)),senza_comuni=(keep&~d['other'][cols]).sum(),prefissi=3)
if __name__=='__main__':
    rows=[]
    for m in ['TR','EU','USA']:
        rows.append(prepare(m))
        print(rows[-1],flush=True)
    save(rows,'igiene')
