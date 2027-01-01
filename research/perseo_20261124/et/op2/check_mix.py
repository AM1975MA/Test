from predict import *
import mix
def calc(m):
    wk,a=read(m,'FULL')
    with np.load(f'data/sim8/{m}_mercato.npz') as e:d=pd.DatetimeIndex(e['days'])
    v=pd.read_csv(O/'mensili.csv').query("area==@m").set_index('mese')
    original=mix.nmax
    mix.nmax=lambda n:original(n)+2
    pr,rows,_,_=predict(m,'FULL',d,wk,a)
    mix.nmax=original
    src=Path(mix.__file__).read_text()
    assert src.count('if len(z)>512:')==1
    aux={};exec(src[src.index('def hurdle'):].replace('if len(z)>512:','if False:'),mix.__dict__,aux)
    exact=aux['hurdle'];result=[]
    for j,(h,row) in enumerate(zip(pr,rows)):
        case=a[h];base=v.loc[row['mese']];test=np.nan
        if j%6==0:
            past=[q['r']/q['state'][2] for q in a if q['b']<=case['t']]
            test=exact(np.concatenate(past),len(past))[0]*case['state'][2]
        result.append(dict(area=m,mese=row['mese'],K=base.K,K_alt=row['K'],k=base.k_soglia,k_alt=row['k_soglia'],limite=base.soglia,alt=row['soglia'],esatto=test,R=base.R,R_alt=row['R'],media=row['media'],top=row['top']))
    return result
if __name__=='__main__':
    with mp.get_context('fork').Pool(3) as pool:
        a=pd.DataFrame(sum(pool.map(calc,AREAS),[]))
    save(a,'sensibilita')
    su=[]
    for (m,f),t in a.groupby(['area',a.mese<'2025']):
        c=lambda r:100*(r-t.media).sum()/(t.top-t.media).sum()
        su.append(dict(area=m,periodo='2022-24' if f else '2025-26',n=len(t),varia_K=(t.K!=t.K_alt).sum(),varia_soglia=(t.k!=t.k_alt).sum(),n_alt=t.alt.count(),soglia=t.limite.median(),mediana_alt=t.alt.median(),max_err_griglia=(t.esatto-t.limite).abs().max(),n_griglia=t.esatto.count(),cattura=c(t.R),cattura_alt=c(t.R_alt)))
    save(su,'robustezza')
