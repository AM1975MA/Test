from pathlib import Path
import pandas as pd,numpy as np,sys,json
P=Path('pv')
def rows(y):
    return json.loads(y.reset_index(drop=True).to_json(orient='records',double_precision=8))
def loadcsv(f):return pd.read_csv('va/out/'+f+'.csv')
def main():
    s=loadcsv('saldi');f=loadcsv('fasi');gr=loadcsv('graduale');h=loadcsv('bande')
    pred=pd.read_parquet(P/'stime.parquet').query('gruppo=="FULL"').sort_values('j')
    mon=pd.read_parquet(P/'mensili.parquet').query('gruppo=="FULL" and metodo=="netto"').sort_values('j')
    grad=pd.read_parquet(P/'graduale.parquet').query('gruppo=="FULL"').sort_values('mese')
    data={}
    for m in ['TR','USA','EU']:
        t=pred[pred.area==m]
        for c in ['c1','c2','s1','s2']:
            v=mon[(mon.area==m)&(mon.sc==c)].copy();b=grad[(grad.area==m)&(grad.sc==c)]
            a=s[(s.area==m)&(s.sc==c)]
            r=f[(f.area==m)&(f.sc==c)&(f.metodo=='netto')];p=gr[(gr.area==m)&(gr.sc==c)]
            k=h[(h.area==m)&(h.sc==c)&(h.misura=='netto')&(h.blocco==6)]
            assert len(v)==len(b)==len(t)==58 and len(a)==9 and len(p)==len(k)==1
            assert np.array_equal(v.mese,t.mese) and np.array_equal(b.mese,t.mese)
            assert abs(a[a.metodo=='netto'].saldo.iloc[0]-v.saldo.iloc[-1])<1e-4
            v['dosato']=b.saldo.to_numpy()
            for col in ['Bhat','Bref','PBhat','B','c1Bpb','c2Bpb']:v[col]=t[col].to_numpy()
            data[m+c]=dict(s=rows(a),f=rows(r),v=rows(v[['mese','azione','stallo','picco','r','z','saldo','base','dosato','Bhat','Bref','PBhat','B','c1Bpb','c2Bpb','ordini','costi']]),g=rows(p)[0],k=rows(k)[0])
    html=Path('va/modello.html').read_text().replace('@@DATA@@',json.dumps(data,ensure_ascii=False,separators=(',',':'),allow_nan=False))
    out=Path(sys.argv[1]) if len(sys.argv)>1 else Path('Perseo_VA1.html')
    out.write_text(html)
if __name__=='__main__':main()
