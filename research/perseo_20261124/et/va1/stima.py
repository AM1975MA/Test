from core import *
signals=['z21','zvol','dd','mercato','continuita','disp','corr']
def frame(mg):
    a=xs[mg];return a
def fit(src,dst,x,y,cut=82,poison=False):
    # Le matrici dei due universi di origine usano solo mesi comuni.
    src=src.loc[(src.j<=cut)].copy()
    if poison:src.loc[src.j>=cut-1,y]=100000
    X=src[x].to_numpy();Y=src[y].to_numpy()
    J=src.j.to_numpy();ends=src.maturita.to_numpy()
    tests=dst[dst.j<=cut]
    V=tests[x].to_numpy();w=len(y);output=[]
    assert np.isfinite(X).all() and np.isfinite(V).all()
    loss=np.zeros((len(J),4,w))+np.nan
    for i,(j,t) in enumerate(zip(tests.j,tests.data)):
        ok=J<=j-2;val=ok&np.isfinite(loss[:,0,0]);n=len(set(J[ok]));nv=len(set(J[val]))
        if n<12:continue
        assert np.isfinite(Y[ok]).all() and max(ends[ok])<t
        if not (J==j).any():continue
        mu=X[ok].mean(0);sd=X[ok].std(0);sd[sd<1e-10]=1
        a=(X[ok]-mu)/sd;b=Y[ok];c=b.mean(0)
        lam=np.array([10,1,.1])[:,None,None]*np.eye(a.shape[1])
        beta=np.linalg.solve(lam+a.T@a/len(a),np.broadcast_to(a.T@(b-c)/len(a),(3,len(x),w)))
        v=(np.vstack([V[i],X[J==j]])-mu)/sd
        h=np.concatenate([np.zeros((len(v),1,w)),np.einsum('ij,kjl->ikl',v,beta)],1)+c
        if y[-1].startswith('P'):h[:,:,-1]=h[:,:,-1].clip(0,1)
        if 'K' in x:
            same=np.r_[tests.K.iloc[i],src.K[J==j]]==2
            h[same]=0
        # Le perdite di validazione contengono solo esiti delle aree sorgente.
        k=loss[val].mean(0).argmin(0) if nv>=4 else np.zeros(w,int)
        r={'j':j,y[0]+'n':n,y[0]+'nv':nv,y[0]+'fine':max(ends[ok])}
        for z,label in enumerate(y):
            for name,num in [('hat',k[z]),('ref',0),('fix',2)]:r[label+name]=h[0,num,z]
            r[label+'idx']=k[z]
        output.append(r)
        loss[J==j]=(h[1:]-Y[J==j,None,:])**2
    return pd.DataFrame(output).set_index('j')
def checked(src,dst,x,y):
    # Simulare due storie troncate e alterare le ultime due etichette a ciascun taglio.
    s=fit(src,dst,x,y)
    for cut in (44,67,81):
        q=fit(src,dst,x,y,cut,True)
        pd.testing.assert_frame_equal(s.loc[:cut],q,check_exact=True)
    return s
def one(mg):
    m,g=mg;dst=frame(mg);s=dst[dst.j>=24]
    other='FULL' if g=='FULL' else g[:2]+('B' if g[-1]=='A' else 'A')
    tr=pd.concat([frame((k,other)) for k in AREAS if k!=m],ignore_index=True)
    tr=tr[tr.groupby('j').j.transform('size')==2].copy()
    tr['T']=tr.B;tr['PT']=tr.PB
    z=s.set_index('j')
    for src,test,x,y in [(dst,dst,signals,['B','Bg','PB']),(s,s,signals+['K','costo'],['beneficioK','Kg','PK']),(s,s,signals+['disps'],['IC','Rpb']),(tr,dst,signals,['T','PT'])]:
        z=z.join(checked(src,test,x,y))
    z['T']=z.B;z['PT']=z.PB
    # Controllo retrospettivo sugli ETF con entrata ed uscita coperte.
    tag=key(m,g);_,pan=read(m,g);a={v['t']:v for v in pan}
    val=[]
    with np.load(P/'previsioni'/f'{tag}.npz') as u:
        for t in s.t:
            v=a[t];o=v['ok']&v['entered'];b=u[f'{t}_score'][o,0];y=v['r'][o]
            val.append(spearmanr(b,y).statistic if len(set(y))>1 and len(set(b))>1 else np.nan)
    z['ICeseg']=val
    return z.reset_index()
def metrics(q):
    rows=[]
    for (m,g),a in q.groupby(['area','gruppo']):
        for y in ['B','Bg','T','beneficioK','Kg','PB','PT','PK','IC','Rpb']:
            f=a.dropna(subset=[y,y+'hat'])
            if y in ['beneficioK','Kg','PK']:f=f[f.K!=2]
            v=f[y].to_numpy();p=f[y+'hat'].to_numpy();l=f[y+'ref'].to_numpy();u=f[y+'fix'].to_numpy()
            if len(f)<1:continue
            base=((l-v)**2).mean();mse=((p-v)**2).mean();sel=p<(.5 if y.startswith('P') else 0)
            rows.append(dict(area=m,gruppo=g,variabile=y,n=len(f),stima=p.mean(),esito=v.mean(),rmse=mse**.5,errore2=mse,base2=base,
               r2=1-mse/base if base else np.nan,fisso=1-((u-v)**2).mean()/base if base else np.nan,
               cor=np.corrcoef(p,v)[0,1] if v.std()*p.std()>0 else np.nan,neg=sel.sum(),pneg=p[sel].mean() if sel.any() else np.nan,
               vneg=v[sel].mean() if sel.any() else np.nan,ppos=p[~sel].mean() if (~sel).any() else np.nan,vpos=v[~sel].mean() if (~sel).any() else np.nan,media_scelta=(f[y+'idx']==0).sum()))
    return pd.DataFrame(rows)
def main():
    global xs
    a=pd.read_parquet(U/'campione.parquet')
    for k,y in [('B','B'),('K','beneficioK')]:a['P'+k]=(a[y]>0).astype(float).where(a[y].notna())
    xs={mg:z for mg,z in a.groupby(['area','gruppo'])}
    q=pd.concat(poolrun(one,list(xs),7),ignore_index=True)
    assert len(q)==5394 and q[['Bhat','That','PBhat']].notna().all().all()
    q.to_parquet(U/'stime.parquet',index=False)
    h=table(metrics(q),'verifica',True)
    p=h[h.gruppo=='FULL']
    table(p,'verifica')
    print(p[p.variabile.isin(['B','PB','T','beneficioK'])][['area','variabile','n','stima','esito','rmse','r2','neg','pneg','vneg','vpos','media_scelta']].round(4).to_string(index=False))
    r=h[h.gruppo!='FULL'].groupby(['area','variabile']).agg(panieri=('r2','size'),vincono=('r2',lambda s:(s>0).sum()),mediana=('r2','median'),vincono_fisso=('fisso',lambda s:(s>0).sum())).reset_index()
    table(r,'trasporto')
    v=q.assign(campione=np.where(q.gruppo=='FULL','intero','metà')).groupby(['area','campione']).agg(n=('IC','size'),ic=('IC','mean'),controllo=('placebo','mean'),n_eseg=('ICeseg','count'),eseg=('ICeseg','mean'),primi=('Rpb','mean'),positivi=('Rpb',lambda s:(s>0).sum())).reset_index()
    print(table(v,'graduatoria').round(4))
if __name__=='__main__':main()
