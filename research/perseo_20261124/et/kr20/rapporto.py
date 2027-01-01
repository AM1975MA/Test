from pathlib import Path
from raccolta import *
import json
def rec(f):return json.loads(f.to_json(orient='records',double_precision=8))
def make():
    a=loadall('conti');q=loadall('mesi')
    c=pd.read_csv(D/'audit_segnali.csv'); c=c.merge(pd.read_parquet(D/'decisioni.parquet')[['area','mese','C_P']].rename(columns={'C_P':'conto'}),on=['area','mese'],validate='one_to_one')
    fields=['regola','interventi','saldo_eur','dd_pct','stallo_max','ordinari_pct','forti_pct','top3_pct','oltre5_pct','forti_inferiori','costi_eur','ordini','supera']
    out={}
    for m in AREAS:
        out[m]=dict(signals=rec(c[c.area==m]))
        for base in ['Z','I150']:
            for sc in ['c1','c2','s1','s2']:
                key=m+base+sc
                val=a[(a.area==m)&(a.base==base)&(a.scenario==sc)]
                u=q[(q.area==m)&(q.base==base)&(q.scenario==sc)]
                assert len(val)==37 and len(u)==37*22
                out[key]=dict(tab=rec(val[fields]),month={k:np.round(f.r_pct.to_numpy(),6).tolist() for k,f in u.groupby('regola')},
                    cut={k:f.taglio.to_list() for k,f in u.groupby('regola')})
    html=Path('pagina.html').read_text()
    Path('Perseo_KR30.html').write_text(html.replace('/*DATA*/',json.dumps(out,separators=(',',':'),allow_nan=False)))
if __name__=='__main__':make()
