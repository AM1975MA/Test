"""Generate an offline HTML reader. The calculation itself is in main.sh."""
from pathlib import Path
import pandas as pd,numpy as np,json
P=Path(__file__).resolve().parent
def read(n):return pd.read_csv(P/'out'/(n+'.csv'))
def slim(name,cols,where=None):
    a=read(name)
    if where:a=a.query(where)
    return json.loads(a[cols.split()].to_json(orient='records',double_precision=8))
def make():
    d={}
    d['metrics']=slim('accounts','market rule start scenario year cagr mdd orders stops vol worst cost_pa','(start==2020 and rule in ["E14","UNICA"]) or (start==2022 and rule in ["pooled","history","fixed_mean","Solo","90_10","75_25","50_50","local","cash","90cash","omit"])')
    d['years']=slim('yearly','market rule year ret mdd','(start==2020 and rule in ["E14","UNICA"]) or (start==2022 and rule in ["pooled","history","fixed_mean","90_10"])')
    d['op']=slim('EU','month fav other base_w w_pooled w_local w_omit D rho vol delta change_role miss127 top_market top_month')
    a=read('monthly').query('(start==2020 and rule in ["E14","UNICA"]) or (start==2022 and rule in ["pooled","90_10","fixed_mean"])')
    d['nav']={}
    for m in ['EU','USA','TR']:
        x=a[a.market==m].pivot(index='month',columns='rule',values='logret')
        d['nav'][m]={r:np.exp(np.r_[0,x[r].cumsum().values]).round(7).tolist() for r in x.columns}
    d['dates']=list(x.index)+['2026-11']
    d['loo']=slim('influence_fit','source month cagr mdd','mode=="drop"')
    d['months']=json.loads(a.query('market=="EU"').pivot(index='month',columns='rule',values='logret').to_json(orient='index'))
    t=(P/'page.html').read_text().replace('DATA_JSON',json.dumps(d,ensure_ascii=False,separators=(',',':')))
    (P.parent/'Perseo_ET35-39_Forensic_Europa.html').write_text(t)
    import subprocess
    subprocess.run(['node',str(P/'render.js'),str(P.parent/'Perseo_ET35-39_Forensic_Europa.html')],check=True)
if __name__=='__main__':make()
