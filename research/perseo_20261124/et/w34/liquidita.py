"""Diagnosi separata dopo aver riscontrato aperture con volume nullo."""
from regole34 import *
import motore32 as mot,regole32 as R
from motore32 import CAP
from lettura34 import ordini
def engine():
    x=CAP.tail
    start=x.index('            past=med[k,j]');end=x.index('        new=reb')
    x=x[:start]+'''            return request if np.isfinite(actual[k,j]) and actual[k,j]>0 else 0
'''+x[end:]
    return mot.mot.build(CAP.head+x)
positive=engine()
def rerun(m,pl,lag,end):
    ids,wt,mode,br,cp,shock=pl[:6]
    dist=mot.mot.Distanza(m,pl,np.zeros(end+1,bool))
    v,f,lim=positive(m,ids,wt,mode,dist,cp,0,end,lag,15,10,1,1.,shock)
    er=CAP.check(m,0,end,v,f,dist,lag,15,10,0.)
    assert np.all(CAP.market_volume[m][f['day'],f['id']]>0)
    return v,f,er
def single(g,m):
    z,d,fer,state,dist=mot.setup(g,m)
    with np.load(q/f'run_{g}_{m}.npz') as ar:
        u={k:ar[k] for k in ['v0','pesi','stop','dates','mo','r0','bounds0','f0','finestra','ids','choice']}
        if g=='FULL':
            for j in [2,3,4]:
                f=ar['f'+str(j)]
                assert np.all(CAP.market_volume[m][f['day'],f['id']]>0)
    dates=pd.DatetimeIndex(u['dates']);mo=u['mo'];end=mo[-1]
    src,_=R.proposte(z,d,fer,state,dist,end)
    book={};bad=[];n=[];oc=[];err=0.;v=np.zeros((2,len(nomi),end+1));dv=[]
    for i,k in enumerate(nomi):
        f=ordini(u,0,i)
        bad.append(int(np.sum(~(CAP.market_volume[m][f['day'],f['id']]>0))))
        if k not in selezione:
            pl=list(src['BP' if k in ['BP','BP_DURATA'] else 'TEMPI'])
            for j,y in [(1,'pesi'),(6,'stop')]:
                pl[j]=pl[j].copy();pl[j][:-1]=u[y][i]
            book[k]=tuple(pl)
        if k==selezione[0]:
            plans,sc=seleziona(book,v[:,:i],mo,dates);book.update(plans)
        if k in ['BP','TEMPI','DURATA'] or g=='FULL':
            a=list(book[k]);a[1]=a[1].copy();a[1][:-1]=u['pesi'][i]
            vv,ff,_,_,_=mot.run(m,k,tuple(a),0,end,'vigilia',{})
            np.testing.assert_array_equal(u['v0'][i],vv);np.testing.assert_array_equal(ff,f)
        for lag in ([0,1] if k in rosa else [0]):
            vv,ff,er=rerun(m,book[k],lag,end);v[lag,i]=vv
            err=max(err,er)
            if lag==0:n.append(len(ff))
    data=metric(v[0],dates)
    for i,k in enumerate(nomi):
        vals=[data[x][i] for x in data]
        dv.append([m,g,k,bad[i],n[i],*vals,*[data[x][i]-data[x][0] for x in data],err])
    if g=='FULL':
        i=nomi.index('DURATA');f=u['finestra'];ids=u['ids']
        for c in range(2):
            starts=np.flatnonzero(f[:,c]&np.r_[True,(~f[:-1,c])|(ids[:-1,c]!=ids[1:,c])])
            for t in starts:
                stop=t+1
                while stop<end and f[stop,c] and ids[stop,c]==ids[t,c]:stop+=1
                pl=list(book['DURATA']);pl[1]=pl[1].copy();pl[1][t:stop,c]=fer[t:stop,c]
                base=mot.run(m,'DURATA',tuple(pl),0,end,'vigilia',{})[0]
                strict=rerun(m,tuple(pl),0,end)[0]
                res=[]
                for ref,without in [(u['v0'],base),(v[0],strict)]:
                    np.testing.assert_array_equal(ref[i,:t+1],without[:t+1])
                    a=metric(np.stack([ref[i],ref[0],without]),dates)
                    res.extend([a[x][0]-a[x][2] for x in ['CAGR','Calmar','Sortino']])
                    res.append(a['Calmar'][2]-a['Calmar'][1])
                oc.append([m,dates[t].date(),c+1,stop-t,*res])
    return dv,oc
def job(g):return [single(g,m) for m in aree]
if __name__=='__main__':
    mot.mot.s.setup_market()
    with mp.get_context('fork').Pool(int(os.getenv('JOBS',5))) as pool:
        a,b=zip(*sum(pool.map(job,sys.argv[1:] or gruppi,chunksize=1),[]))
    df=pd.DataFrame(sum(a,[]),columns='area gruppo metodo nulli_base ordini CAGR maxDD Calmar Sortino dCAGR dmaxDD dCalmar dSortino errore'.split())
    om=pd.DataFrame(sum(b,[]),columns='area data posto giorni CAGR Calmar Sortino senza_vs_BP v_CAGR v_Calmar v_Sortino v_senza_vs_BP'.split())
    print(df.shape,df.errore.max(),df.nulli_base.sum(),len(om))
    if not sys.argv[1:]:
        save('volumi',df);save('esclusioni',om)
        assert len(om)==len(pd.read_csv(p/'segnali.csv'))
