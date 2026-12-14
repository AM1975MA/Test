"""Scheda di consultazione individuale offline, senza rete o telemetria."""
from comune import *
import json,re
def num(x,mul=1,dig=3):
    return round(float(x)*mul,dig) if pd.notna(x) else None
def data():
    def read(s):
        return pd.read_csv(RES/s)
    sc=read('strumenti21.csv.gz')
    cov=read('copertura.csv')
    more=read('dettaglio.csv.gz')
    sig=more[(more.h=='21')&(more.modo=='comune')]
    index=['market','ticker']
    sc=sc.merge(cov,on=index,validate='1:1').merge(sig[index+['n']].rename(columns={'n':'pooled'}),on=index,validate='1:1')
    other=more[more.modo=='singolo'].set_index(index+['h'])
    rows=[];keys={}
    for v in sc.to_dict('records'):
        m=v['market'];t=v['ticker']
        assert re.fullmatch(r'[A-Za-z0-9._&^+-]+',t),t
        keys[m,t]=len(rows)
        rec=[t,m,v['n'],v['mesi'],v['barre'],v['misure'],v['pooled']]
        for metric,mult in [('Brier',1000),('MSE',10000)]:
            table=[]
            for co in ['CB','PB','OB','TO','CT']:
                stem=co+'_'+metric+'_'
                table.append([num(v[stem+key],mult,4) for key in ['tot','prima','dopo','lo','hi']])
            rec.append(table)
        rr=[]
        for h in ['1','5','10','21','M']:
            z=v if h=='21' else other.loc[(m,t,h)]
            rr.append([int(z['n'])]+[num((z['B_'+a]-z['C_'+a])/z['B_'+a],100) if z['B_'+a]>0 else None for a in ('Brier','MSE')])
        rec.append(rr)
        rows.append(rec)
    tr=[{} for _ in rows]
    for v in read('transizioni_etf.csv.gz').itertuples():
        tr[keys[v.market,v.ticker]][v.tr]=[v.n,v.mesi]+[num(k,100,2) for k in (v.past,v.fut,v.up,v.excess)]
    return json.dumps([rows,tr],separators=(',',':'),ensure_ascii=False,allow_nan=False)
if __name__=='__main__':
    dest=OUT.parent/'Perseo_ET24_Atlante.html'
    dest.write_text(Path('codice/atlante.html').read_text().replace('/*DATI*/',data()))
    print(dest,dest.stat().st_size)
