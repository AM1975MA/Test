"""Portable HF06B comparison, generated only from public research tables."""
from pathlib import Path
import pandas as pd
def fmt(x,sign=True):
    return format(x*100,'+.2f' if sign else '.2f').replace('.',',').replace('-','−')
def read(name):return pd.read_csv('results/'+name+'.csv',float_precision='round_trip')
M={'USA':'USA','EU':'Europa','TR':'Trade Republic'}
A={'Regolare':'Percorso più regolare','BassaVol':'Volatilità inferiore','TotoStretto':'Fascia Toto più stretta','Accordo':'Regolarità e bassa volatilità concordi'}
def bar(x):
    direction='p' if x>=0 else 'n'
    w=abs(x)*100*28
    assert w<=50
    return f'<div class="value"><b>{fmt(x)}</b><div class="axis"><i class="{direction}" style="width:{w:.4f}%"></i></div></div>'
def page():
    data=read('B_parita').set_index(['sample','market','arm'])
    b=read('B_bande').query('block==6').set_index(['market','arm','metric'])
    live=read('B_conto_confronti').query('scenario=="base"').set_index(['market','arm'])
    body=[]
    for tag in ['near','all']:
        blocks=[]
        for m,market in M.items():
            first=data.loc[(tag,m,'Regolare')]
            rows=[]
            for arm,label in A.items():
                r=data.loc[(tag,m,arm)]
                a,c=live.loc[(m,arm),['changes','delta_cagr']]
                if tag=='near':
                    text=f'{int(r.n_disagree)} preferenze diverse dal rango · '+(f'1 piano cambiato, {fmt(c)} punti di CAGR' if a else 'Nessun piano cambiato')
                    v,w=r.vs_rank,r.avoiddd
                else:
                    risk=b.loc[(m,arm,'avoiddd')]
                    v,w=b.loc[(m,arm,'vs_rank'),'estimate'],risk.estimate
                    text=f'Calo evitato, intervallo al 95% da {fmt(risk.lo)} a {fmt(risk.hi)} punti'
                rows.append(f'<div class="row"><strong>{label}</strong>{bar(v)}{bar(w)}<small>{text}</small></div>')
            desc=(f'{int(first.n)} coppie · {int(first.months)} mesi · {int(first.n_dd)} coppie con aperture complete' if tag=='near'
                  else '51 mesi per il rendimento · 49 mesi comuni per il calo')
            blocks.append(f'<section><h2>{market}</h2><p>{desc}</p><div class="row hd"><span>Preferenza</span><span>Rendimento in più</span><span>Calo evitato</span></div>{"".join(rows)}</section>')
        note=('Lo scarto di previsione è al massimo di 0,25 punti. I numeri sotto le barre mostrano quante volte cambia la preferenza e cosa succede nel conto dopo costi e vincoli. Le coppie dello stesso mese condividono alcuni ETF.' if tag=='near' else
              'Nessun limite allo scarto di previsione. Per il calo usiamo le date con aperture complete per almeno una coppia in ogni mercato. Intervalli simultanei su 30 confronti, con blocchi di sei mesi. Se includono zero il beneficio resta incerto.')
        body.append(f'<div id="{tag}"><p class="note">{note}</p>{"".join(blocks)}</div>')
    return Path('lettore.template').read_text().replace('<!--DATA-->',''.join(body))
if __name__=='__main__':
    a=page()
    assert a.count('<section>')==6 and a.count('class="axis"')==48 and 'nan' not in a.lower()
    Path('Perseo_HF06.html').write_text(a)
