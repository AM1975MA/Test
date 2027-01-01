from common import *
from scipy.stats import rankdata
U=Path('replica6/privati6')
def sample(m,h):
    f=pd.read_parquet(U/f'{m}_{h}_b.parquet');s=pd.read_parquet(U/f'{m}_{h}.parquet')
    b=pd.read_parquet(U/f'{m}_giorni_b.parquet')[h]
    assert f[['data','j','alto','valido']].equals(s[['data','j','alto','valido']])
    f['y']=s.y
    f=f.loc[f.comune & f.data.isin(b.index[b.delta.notna()])].sort_values(['data','j'])
    rng=np.random.default_rng(seed+h)
    out=[]
    for date,g in f.groupby('data'):
        i=b.index.get_loc(date);n=len(g)
        assert n>=3 and g.y.notna().all()
        mom,vol,beta,x,y=rankdata(g[['mom','vol','beta','freq','y']],axis=0).T
        X=np.column_stack([np.ones(n),mom,vol,beta])
        # Regola di spareggio indipendente dal rendimento futuro.
        tie=rng.random(n);pseudo=rng.random(n)
        def top(a):return np.lexsort((tie,a))[-1]
        l={'grezzo':x};jm=top(mom)
        if n>=8 and np.linalg.matrix_rank(X)==4:
            z=np.stack([x,y],axis=1)
            u,v=(z-X@np.linalg.lstsq(X,z,rcond=None)[0]).T
            if np.linalg.norm(u)>1.e-8 and np.linalg.norm(v)>1.e-8:
                assert abs(np.corrcoef(u,v)[0,1]-b.parziale.loc[date])<1.e-8
                l['residuo']=u
        r=g.y.values*1e4;j=g.j.values
        for method,value in l.items():
            a=top(value);pl=np.argmax(np.where(np.arange(n)!=a,pseudo,-1))
            out.append((m,h,method,date,i,i%h,n,j[a],j[pl],r[a],r[pl],r[jm],(r.sum()-r[a])/(n-1),a==jm))
    t=pd.DataFrame(out,columns='area H metodo data i fase n j p evento placebo momentum altri pari'.split())
    assert len(t[t.metodo=='residuo'])==b.parziale.count() and len(t[t.metodo=='grezzo'])==b.delta.count()
    return t,b.index
def prepare():
    requests={};ph=[];data=[];rows=[]
    for m in areas:
        series={};sums={}
        for h in (5,21):
            t,idx=sample(m,h);data.append(t)
            for tag,g in t.groupby('metodo'):
                a=g[g.fase==0]
                key=f'{m}_{h}_{tag}'
                if len(a)>=2:
                    requests[key]=('event_study',dict(event_returns=a.evento.tolist(),placebo_returns=a.placebo.tolist(),
                        event_tickers=('t'+a.j.astype(str)).tolist(),placebo_tickers=('t'+a.p.astype(str)).tolist(),seed=seed,n_permutations=10000))
                for test in ['placebo','altri','momentum']:
                    diff=g.evento-g[test]
                    for phase,part in diff.groupby(g.fase):
                        ph.append([key,test,phase,len(part),part.mean(),(part>0).mean()])
                    x=diff[g.fase==0];k=(key,test)
                    series[k]=pd.Series(x.values,index=a.data)
                    sums[k]=dict(id=key,controllo=test,N=len(a),date_totali=len(g),inizio=a.data.min(),fine=a.data.max(),
                          media_evento=a.evento.mean(),mediana=x.median(),successo=(x>0).mean(),pari=(x==0).mean(),
                          esclusi3=x.sort_values().iloc[:-3].mean(),tutte_fasi=diff.mean(),fasi_positive=(diff.groupby(g.fase).mean()>0).sum())
        # Giorni senza eventi nel calendario mantenuti, anche per la fase zero.
        frame=pd.DataFrame(series).reindex(idx);frame=frame.loc[frame.first_valid_index():frame.last_valid_index()]
        for k,mu,lo,hi,p,r in zip(series,*bands(frame,126)):
            rows.append(dict(**sums[k],delta_pb=mu,inf=lo,sup=hi,p_max=p,rep=r))
    pd.concat(data,ignore_index=True).to_parquet(P/'eventi.parquet')
    pd.DataFrame(rows).to_csv(P/'eventi.csv',index=False)
    write(pd.DataFrame(ph,columns=['id','controllo','fase','N','delta_pb','frequenza']),'tc02_fasi')
    req('tc02',requests)
def finish():
    out=answers('tc02');a=pd.read_csv(P/'eventi.csv');write(a,'tc02')
    z=pd.json_normalize([dict(id=k,**v) for k,v in out.items()])
    write(z,'tc02_plugin')
    print(a.query("controllo!='placebo'")[['id','controllo','N','delta_pb','inf','sup','successo','esclusi3','tutte_fasi','fasi_positive']].round(3).to_string(index=False))
    print(z.columns.tolist())
if __name__=='__main__':prepare() if sys.argv[1]=='prepare' else finish()
