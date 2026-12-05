from pathlib import Path
import argparse
import json
import pandas as pd
from valuta import read,paired,audit_prefix

def evaluate(full,prefix,out):
    choice=json.loads((out/'scelte.json').read_text())
    rule,base=choice['curvatura'],choice['base']
    rows=[];checks=[];stat=[]
    for m in ['EU','USA','TR']:
        d=read(full,m,'origini.csv.gz');sub=read(full,m,'inversioni_note.csv.gz')
        for metric in ['errore','errore_forma']:
            rows.append((m,'tutte',metric,d[d.metodo==rule].famiglie.sum(),d.origine.nunique(),*paired(d,metric,rule,base)))
            for group,v in sub.groupby('forma_nota'):
                rows.append((m,group,metric,v[v.metodo==rule].esempi.sum(),v.origine.nunique(),*paired(v,metric,rule,base)))
        checks.extend(audit_prefix(m,full,prefix,['impronte.csv','origini.csv.gz','orizzonti_date.csv.gz','forme.csv.gz','inversioni_note.csv.gz']))
        for method,v in d.groupby('metodo'):
            stat.append((m,method,v.errore.mean(),v.errore_rendimento.mean(),v.errore_forma.mean(),v.direzione21.mean()))
    pd.DataFrame(checks,columns=['mercato','file','righe_identiche']).to_csv(out/'verifica_prefisso_curva.csv',index=False)
    pd.DataFrame(stat,columns='mercato metodo errore errore_rendimento errore_forma direzione21'.split()).to_csv(out/'conferma_curva.csv',index=False)
    pd.DataFrame(rows,columns='mercato gruppo misura esempi date riduzione limite_inf limite_sup'.split()).to_csv(out/'curvatura_appaiata.csv',index=False)

if __name__=='__main__':
    a=argparse.ArgumentParser()
    for arg in ('full','prefix','out'):a.add_argument(arg,type=Path)
    p=a.parse_args();evaluate(p.full,p.prefix,p.out)
