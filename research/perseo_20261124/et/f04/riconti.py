"""F04. Ricalcoli dagli archivi W e verifica delle due copie W26. Passare le due directory private e quella di uscita."""
import numpy as np,pandas as pd,io,sys,hashlib,fitz
from zipfile import ZipFile
from pathlib import Path
src,src2,out=map(Path,sys.argv[1:4])
out.mkdir(exist_ok=True,parents=True)
def digest(b):return hashlib.sha256(b).hexdigest()
def get(n):return (src2 if n==26 else src)/('Perseo_W%d.zip'%n)
def doc(z):
    x=z.read('Perseo_W26.pdf');y=(src2/'Perseo_W26.pdf').read_bytes()
    a=fitz.open(stream=x,filetype='pdf');b=fitz.open(stream=y,filetype='pdf')
    assert len(a)==len(b)
    rows=[]
    for i,(p,q) in enumerate(zip(a,b)):
        u,v=[page.get_pixmap(dpi=180) for page in [p,q]]
        assert (u.width,u.height)==(v.width,v.height)
        pix=[np.frombuffer(t.samples,dtype=np.uint8).reshape(-1,3) for t in (u,v)]
        rows.append([i+1,digest(x),digest(y),p.get_text()==q.get_text(),digest(u.samples),digest(v.samples),len(pix[0]),np.any(pix[0]!=pix[1],1).sum()])
    pd.DataFrame(rows,columns='pagina archivio_PDF singolo_PDF testo_identico RGB_archivio RGB_singolo pixel pixel_diversi'.split()).to_csv(out/'W26_PDF.csv',index=False)
    print('W26 PDF',len(rows),sum(r[-1] for r in rows),flush=True)
with ZipFile(get(28)) as z:
    days={m:np.load(io.BytesIO(z.read('W28/privato/FULL_'+m+'.npz')))['dates'] for m in ['TR','USA','EU']}
rows=[]
for k,name in zip([17,20,23,26,28,29],['conti','conti','conti','conti','capienza','esecuzione']):
    z=ZipFile(get(k));pre='W%d/privato/'%k
    if k==26:doc(z)
    f=('W17/' if k==17 else pre)+name+'.csv'
    data=pd.read_csv(z.open(f)).rename(columns={'modello':'metodo','g':'gruppo','risultato':'CAGR','dd':'maxDD','calo':'maxDD','commissioni_15pb':'costi'})

    errors=[]
    for (m,g),d in data.groupby(['area','gruppo']):
        file={17:f'{g}/{m}_conti',20:f'{g}_{m}',23:f'{g}_{m}',26:f'KO/{g}_{m}',28:f'cap_{g}_{m}',29:f'ex_{g}_{m}'}[k]
        with np.load(io.BytesIO(z.read(pre+file+'.npz'))) as a:
            for r in d.itertuples():
                sc=getattr(r,'scenario','base')
                label=r.metodo+('' if k==17 or (sc=='base' and k in [20,23]) else '_'+sc)
                if label not in a:
                    print('assente',k,label,flush=True);continue
                v=a[label];orders=a[label+('_f' if k==29 else '_ord')]
                dates=days[m][-len(v):]
                assert len(v)>650 and len(v)<800 and all(v>0)
                if k==26:
                    lo,hi={'totale':(0,34),'pre26':(0,24),'2024':(0,12),'2025':(12,24),'2026':(24,34)}[r.periodo]
                    months=a['mo'][48:83]
                    i,j=months[lo],months[hi]
                    orders=orders[(orders['day']>=i)&(orders['day']<j)]
                    v=v[i-months[0]:j-months[0]+1];dates=a['dates'][i:j+1]
                cagr=100*((v[-1]/v[0])**(365.2425/((dates[-1]-dates[0])/np.timedelta64(1,'D')))-1)
                if k==26 and hi-lo<=12:cagr=100*(v[-1]/v[0]-1)
                dd=100*(v/np.maximum.accumulate(v)-1).min()
                errors.append([abs(cagr-r.CAGR),abs(dd-r.maxDD),abs(v[-1]-getattr(r,'saldo',v[-1])),abs(len(orders)-r.ordini),abs(orders['fee'].sum()-getattr(r,'costi',orders['fee'].sum()))])
    e=np.array(errors);mx=e.max(0)
    rows.append([f'W{k}',f,len(data),len(e),*mx,int(np.any(e>[2e-6,2e-6,1e-4,0,1e-4],axis=1).sum())])
    print(rows[-1],flush=True)
    pd.DataFrame(rows,columns='sigla tabella attesi confrontati err_CAGR_pp err_MaxDD_pp err_saldo err_ordini err_costi fuori_tolleranza'.split()).to_csv(out/'riconti.csv',index=False)
