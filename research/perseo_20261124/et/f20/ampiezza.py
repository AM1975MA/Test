"""Diagnosi successiva su rinvii di P di maggiore importo. Numeri per evento, nessun cambio di politica."""
from pathlib import Path
import numpy as np,pandas as pd,sys
from criteri import G,S
out=Path('f20/risultati');rows=[];cases=[];crit=[]
for m in sys.argv[1:] or ['TR','USA','EU']:
    with np.load(f'sim8/{m}_mercato.npz') as e:
        days=e['days'];op=e['op'];obs=e['ok'];lo=e['lo'];pc=e['pc'];mo=e['mo']
    with np.load(f'orig/run/{m}_piani.npz') as z:base={g:z[g+'_br'] for g in G}
    with np.load(f'sim20/{m}_azioni.npz') as az,np.load(f'sim20/{m}_rami.npz') as br:
        for g in G:
            with np.load(f'orig/work/W31/privato/distanze/{g}_I.npz') as ds:
                d=ds[m]
            for sc in S:
                kk=f'lungo_{g}_{sc}_P';z=az[kk];b=br[kk];lag=int(sc[-1])
                for i in np.flatnonzero((z[:,-1]>0)&(z[:,1]+10<=mo[-1])):
                    h,k,a,j=map(int,z[i,:4]);prev=z[i,4];dly=int(z[i,9]);opt=[0,1,3,5].index(dly)
                    alt=(b[i,:,0]-b[i,0,0])*10000/prev;real=alt[opt]
                    nr=int(b[i,opt,2]);gap=z[i,5]/prev
                    tag=str(days[k])[:7]
                    u=dict(area=m,gruppo='catalogo' if g=='FULL' else 'panieri',scenario=sc,mese=tag,
                          oltre_meta=gap>.5,esito=real,negativo=real< -1.e-7,perdita_oltre5=real< -500,positivo=real>1.e-7,
                          una=alt[1],tre=alt[2],cinque=alt[3])
                    rows.append(u)
                    if g=='FULL':
                        cases.append(dict(**u,attesa=dly,effettiva=nr))
                    if m=='TR' and tag=='2026-06' and sc=='c1' and g=='FULL':
                        idx=np.arange(k,k+nr)
                        stop=np.where(base[g][idx-lag],d[idx-lag,a],.055)
                        assert obs[k:k+11,[a,j]].all()
                        margin=lo[idx,a]/(pc[idx,a]*(1-stop))-1
                        assert (margin>0).all()
                        # Nessun codice, prezzo, ordine o posizione individuale nel riepilogo pubblico.
                        crit.append(dict(area=m,scenario=sc,mese=tag,aperture_complete=True,sedute=nr,
                                 variazione_uscente=100*(op[k+nr,a]/op[k,a]-1),variazione_entrante=100*(op[k+nr,j]/op[k,j]-1),
                                 soglia_toccata=bool((margin<=0).any()),minimo_margine_percento=100*margin.min(),netto_pb=real))
    print(m,flush=True)
d=pd.DataFrame(rows)
assert len(crit)==1
pd.DataFrame(crit).to_csv(out/'episodio.csv',index=False,float_format='%.10g')
pd.DataFrame(cases).to_csv(Path('sim20')/'rinvii_effettivi.csv',index=False,float_format='%.10g')
agg=[]
for period,mask in [('totale',d.mese!=''),('senza26',d.mese<'2026-01'),('senza_giugno26',d.mese!='2026-06')]:
    a=d[mask].groupby(['area','gruppo','scenario','oltre_meta']).agg(n=('esito','size'),mesi=('mese','nunique'),media=('esito','mean'),mediana=('esito','median'),
        peggioramento=('negativo','sum'),miglioramento=('positivo','sum'),oltre5=('perdita_oltre5','sum'),peggiore=('esito','min'),una=('una','mean'),tre=('tre','mean'),cinque=('cinque','mean')).reset_index()
    a['periodo']=period
    agg.append(a)
pd.concat(agg).to_csv(out/'dimensione.csv',index=False,float_format='%.10g')
