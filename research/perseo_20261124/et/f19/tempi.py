"""Diagnosi successiva su decisioni appaiate. Nessun nuovo conto e nessuna selezione esterna."""
import sys
import pandas as pd,numpy as np
from pathlib import Path
from criteri import G
out=Path('f19/risultati')
rows=[]
for m in sys.argv[1:] or ['TR','USA','EU']:
    with np.load(f'sim8/{m}_mercato.npz') as e:
        mo=e['mo']
    with np.load(f'sim3/{m}_nav.npz') as H:
        for g in G:
            h=H[f'lungo_{g}_c1_H'][mo];st=h[1:]/h[:-1]>=1.1
            for sc in ['c1','c2']:
                with np.load(f'sim19/{m}_{g}_{sc}_fit.npz') as d:
                    y=d['y'];z=d['z'];p=d['pred'][:,2,4:];base=d['base'][:,4:];count=d['count']
                ok=np.isfinite(p[:,0])&np.isfinite(y[:,0])
                t=np.searchsorted(mo,z[:,1],'right')-1
                dec=np.column_stack([np.zeros(len(z)),p]).argmax(1)
                plain=np.column_stack([np.zeros(len(z)),base]).argmax(1)
                r=10000*np.column_stack([np.zeros(len(z)),y[:,1:4]])
                for tag,mask in [('tutte',ok),('ord22',ok&(t>=24)&(t<47)&~st[t]),('pre24',ok&(t<48)),('dal24',ok&(t>=48)),('senza26',ok&(t<72))]:
                    jj=np.where(mask)[0];n=len(jj)
                    if n==0:continue
                    mix=np.zeros(4);temp=0.
                    for anno in np.unique(t[jj]//12):
                        j=jj[t[jj]//12==anno]
                        mix+=np.bincount(dec[j],minlength=4)
                        temp+=np.bincount(dec[j],minlength=4)@r[j].mean(0)
                    assert mix.sum()==n
                    realized=r[jj,dec[jj]]
                    best=realized.max()
                    rows.append(dict(area=m,gruppo=g,scenario=sc,periodo=tag,n=n,subito=mix[0],attesa1=mix[1],attesa3=mix[2],attesa5=mix[3],
                          A=realized.mean(),stessa_frequenza=temp/n,scelta=realized.mean()-temp/n,
                          media_storica=r[jj,plain[jj]].mean(),fissa1=r[jj,1].mean(),fissa3=r[jj,2].mean(),fissa5=r[jj,3].mean(),
                          senza_migliore=(realized.sum()-best)/(n-1) if n>1 else np.nan))
tab=pd.DataFrame(rows)
tab[tab.gruppo=='FULL'].to_csv(out/'durate.csv',index=False,float_format='%.10g')
a=tab[tab.gruppo!='FULL'].copy()
for col in ['A','scelta','media_storica','fissa1','fissa3','fissa5']:a['positivi_'+col]=a[col]>1.e-7
s={x:('sum' if x.startswith('positivi_') else 'median') for x in a.columns[4:]}
a.groupby(['area','scenario','periodo'],as_index=False).agg(s).to_csv(out/'durate_panieri.csv',index=False,float_format='%.10g')
