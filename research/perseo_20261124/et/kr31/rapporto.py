"""Rapporto privato offline. Rendimenti mensili per 93 portafogli, dati giornalieri negli archivi."""
import numpy as np,pandas as pd,json
from pathlib import Path
D=Path('private')
def main():
    q=pd.read_csv(D/'deltaX.csv');d=pd.concat([pd.read_csv(D/'conti.csv'),pd.read_csv(D/'nuovi.csv')],ignore_index=True)
    rules=['Z','IF','I','F','Debole','IF5','Rientro','Prudente','Lieve','Comune','Divergenza','Conferma','Breve']
    metrics=['ordinari','picchi','stallo','triennio','finale','calo','persi','n_picchi','ord22','forti','top3','recente','spese36','toll','senza3','sopra5','ordini']
    val={};grps=sorted(d.gruppo.unique());scens=['c1','c2','v1','v2','s1','s2']
    for (m,g),a in d.groupby(['area','gruppo']):
        with np.load(D/f'{m}_date.npz') as z:mo=z['mo']
        with np.load(D/f'{m}_{g}_nav.npz') as z,np.load(D/f'{m}_{g}_aggiunta.npz') as p:
            b=dict(z);b.update(dict(p))
        for sc,t in a.groupby('scenario'):
            v=t.set_index('regola').loc[rules,metrics].round(6)
            y=np.stack([b[sc+'_'+k][mo] for k in rules])
            pct=(100*(y[:,1:]/y[:,:-1]-1)).round(6)
            np.testing.assert_allclose(100*(y[:,60]/y[:,24]-1),v.triennio,atol=.000001)
            val[m+g+sc]=[json.loads(v.to_json(orient='values')),pct.tolist()]
    assert len(val)==558 and len(q)==6696
    summ={}
    for (m,sc,k),u in q[q.gruppo!='FULL'].groupby(['area','scenario','regola']):
        summ[m+sc+k]=[int(u.ord_ok.sum()),int((u.n_picchi>0).sum()),int(u.severo.sum()),int(u.insieme.sum()),int(u.stallo_ok.sum()),round(u.d_ordinari.median(),4)]
    raw=dict(val=val,rules=rules,grps=grps,summary=summ)
    Path('Perseo_KR39.html').write_text(Path('pagina.html').read_text().replace('/*DATI*/',json.dumps(raw,separators=(',',':'),allow_nan=False)))
if __name__=='__main__':main()
