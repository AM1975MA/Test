"""F16. Quadro sintetico e controlli fra tabelle aggregate."""
from pathlib import Path
import pandas as pd,numpy as np,sys
from criteri import S
from segnali import NUOVE
O=Path(sys.argv[1])
def d(f):return pd.read_csv(O/(f+'.csv'))
def w(f,a):pd.DataFrame(a).to_csv(O/(f+'.csv'),index=False,float_format='%.10g')
records=[];best=[];check=[]
for m in ['TR','USA','EU']:
    cat=d('catalogo_'+m)
    for sc in S:
        c=cat[cat.scenario==sc].set_index('regola')
        f=d('criteri_'+sc)
        full=f.query("gruppo=='FULL' and area==@m").set_index('regola')
        halves=f.query("gruppo!='FULL'")
        dep=d('dipendenza').query("scenario==@sc and area==@m and base=='Z'").set_index('prova')
        assert len(full)==12 and len(halves)==1080
        z=c.loc['Z']
        for k,r in c.iterrows():
            rec=dict(area=m,scenario=sc,regola=k,**{j:r[j] for j in ('n_ord22','ord22','n_ord47','ord47','da22','n_forti','forti','sopra10','CAGR','MaxDD','stall_pre','pausa_giorni','finale','nuovo24','ordini','costi','ordi_post')},
                rapporto_Z=100*(100+r.forti)/(100+z.forti),delta_22=r.ord22-z.ord22,delta_47=r.ord47-z.ord47)
            if k in NUOVE:
                sub=halves[halves.regola==k];loc=sub[sub.area==m]
                rec.update(criteri=int(full.loc[k,'soddisfatti']),tutti30=loc.tutti.sum(),tutti90=sub.tutti.sum(),
                    ord22_migliore90=sub.ord22_Z.sum(),forti_salvi90=sub.forti_Z.sum(),entrambi90=(sub.ord22_Z*sub.forti_Z).sum())
            if k in dep.index:rec.update(mese=dep.loc[k,'migliore_ord22'],scarto_senza=dep.loc[k,'senza_ord22'])
            records.append(rec)
        b=d('bande_'+sc+'_ord22')
        for k in NUOVE:
            a=b.query("area==@m and gruppo=='catalogo' and prova==@k and base=='Z'")
            assert len(a)==3
            check.append(dict(area=m,scenario=sc,regola=k,positivi=(a.basso>0).sum(),negativi=(a.alto<0).sum()))
    rr=d('mensili').query("area==@m")
    for j in rr.itertuples():
        if j.forte:best.append(dict(area=m,mese=j.mese,Z=j.Z,h=j.h,d=j.d,C=j.C,P=j.P,delta_P=j.P-j.Z,delta_C=j.C-j.Z,delta_d=j.d-j.Z))
w('quadro',records);w('rialzi',best);w('controllo_bande',check)
df=pd.DataFrame(records)
print(df.query("area=='TR' and scenario=='c1' and criteri==criteri")[['regola','ord22','ord47','rapporto_Z','criteri','tutti90','scarto_senza']].round(5).to_string(index=False))
assert (df.query("area=='TR' and scenario=='c1' and regola=='Z'").ord22+5.248405).abs().max()<1e-5
