from pathlib import Path
import pandas as pd,numpy as np
from html import escape
R=Path('results206')
df=pd.read_csv(R/'confronto.csv').set_index('tag')
def n(x,d=2):return f'{x:,.{d}f}'.replace(',',' ').replace('.',',').replace('-','−')
def pct(x):return n(x)+'%'
def table(cols,rows):
    return '<div class="scroll"><table><thead><tr>'+''.join('<th>'+v+'</th>' for v in cols.split('|'))+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+str(c)+'</td>' for c in row)+'</tr>' for row in rows)+'</tbody></table></div>'
def chart():
    out=['<svg viewBox="0 0 760 305" role="img" aria-label="Patrimonio giornaliero U-A in migliaia di euro">']
    for i in [0,20,40,60,80,100]:
        y=270-i*2.5
        out.append(f'<path d="M37 {y}H748" stroke="#d3dedd"/><text x="4" y="{y+4}">{i}</text>')
    for m,c in [(3,'#006663'),(15,'#af5019')]:
        v=pd.read_csv(R/'lean'/f'U-A_{m}_std.csv',parse_dates=['date'])
        x=37+711*(v.date-v.date.iloc[0]).dt.days/2496
        xy=' '.join(f'{a:.2f},{270-.0025*b:.2f}' for a,b in zip(x,v.nav))
        out.append(f'<polyline points="{xy}" stroke="{c}" stroke-width="1.7" fill="none"/>')
    for year,idx in v.groupby(v.date.dt.year).groups.items():
        out.append(f'<text x="{x[idx[0]]-5:.1f}" y="295">{year}</text>')
    return ''.join(out)+'</svg>'
out=['''<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Perseo · ET206-L</title>
<style>body{font:16px/1.53 system-ui,sans-serif;background:#f3f6f5;color:#142d37;margin:0}main{max-width:950px;margin:auto;background:white;padding:clamp(16px,4vw,48px)}h1{font-size:clamp(32px,5vw,51px);line-height:1.07;letter-spacing:-.04em;margin:.45em 0}h2{font-size:24px;line-height:1.2;margin:36px 0 12px;border-top:1px solid #c9d6d7;padding-top:20px}p{max-width:80ch}small{font-size:13px;font-weight:650;color:#006663;letter-spacing:.07em}b{color:#006663}.s{color:#af5019}.scroll{overflow-x:auto}table{font:14px/1.3 system-ui;width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums}th,td{text-align:right;white-space:nowrap;padding:9px 10px;border-bottom:1px solid #deebe8}th:first-child,td:first-child{text-align:left;position:sticky;left:0;background:#f3f7f6;font-weight:600}th,th:first-child{background:#173942;color:white}svg{width:100%;font:15px system-ui;fill:#37515c}.note{font-size:14px;color:#425b60}details{margin-top:22px}summary{cursor:pointer;font-weight:700;color:#006663;margin:16px 0}article{padding:10px 18px;background:#edf6f2;border-left:4px solid #006663}a{color:#006663}@media print{body{background:white}main{padding:0}tr,article,svg{break-inside:avoid}h2{break-after:avoid}.scroll{overflow:visible}table{font-size:11px}}</style><main>
<small>PERSEO &nbsp; / &nbsp; ET206-L &nbsp; / &nbsp; 25 DIC 2026</small>
<h1>Quanto pesano i vincoli su TR?</h1>
<p>Con 10.000 € iniziali, U-A raggiunge <b>70.193,45 €</b> nella simulazione base. Il limite dell’1% riduce l’investimento medio e cambia sia il rendimento sia il rischio. Resta una prova di stress.</p>
<article><b>LEAN e Python coincidono nei 66 confronti principali.</b> I 22 modelli usano gli stessi piani dal 2 gennaio 2020 al 2 novembre 2026. La replica verifica la contabilità e l’esecuzione simulata. La liquidità effettiva del broker resta da verificare.</article>
<h2>U-A con i piani storici C</h2>
<p class="note"><b>━ Base ET207</b> &nbsp; <b class="s">━ Stress P originale</b> &nbsp; Patrimonio in migliaia di euro, dividendi inclusi.</p>''',chart()]
labels={-1:'Q rettificato',0:'Nominale frazionario',3:'Base ET207',7:'Base + tetto 1%',11:'Base + extra vendita',15:'P con entrambi'}
def line(k):
    z=df.loc[f'U-A_{k}_std']
    return [labels[k],pct(z.python_cagr),pct(z.lean_cagr),pct(z.python_dd),pct(z.lean_dd),pct(z.media_investita),n(z.lean_eur)]
out.append(table('Conto|CAGR Py|CAGR LEAN|DD Py|DD LEAN|Investito|Finale €',[line(k) for k in labels]))
out.append('''<p class="note">CAGR su giorni effettivi con anno di 365,2425 giorni. DD come perdita massima fra aperture prima degli ordini. Imposte escluse. U-A base perde il 26,02% fra il 9 gennaio e il 19 marzo 2020. In P il massimo calo va dal 20 gennaio al 22 aprile 2025.</p>
<h2>Dal 34,50% di Q al 23,65% di P</h2><p>La prima riga isola il passaggio a prezzi nominali e dividendi separati. Le altre quattro ripartiscono le interazioni facendo la media sui 24 ordini di inserimento dei vincoli. L’ultima colonna misura l’effetto di aggiungere il solo vincolo quando gli altri tre sono attivi.</p>''')
a=pd.read_csv(R/'attribuzione.csv').query("modello=='U-A' and mask==15")
c=a.query("metrica=='lean_cagr'")
d=a.query("metrica=='lean_dd'")
out.append(table('Vincolo|CAGR · punti|DD · punti|CAGR se ultimo · punti',[[k,n(u,3),n(v,3),'—' if pd.isna(w) else n(w,3)] for k,u,v,w in zip(c.fattore,c.shapley_pp,d.shapley_pp,c.con_meno_senza_pp)]))
out.append('''<p>Il tetto limita gli acquisti all’1% del volume mediano precedente e riduce 142 richieste. L’extra di 50 punti base si applica a 4 vendite in P e a 46 senza il tetto. Questa interazione spiega perché il suo peso cambia così tanto. Gli ordini oltre il volume giornaliero Xetra sono 7 nella base e 2 in P.</p>
<h2>Quali costi contano nella base?</h2><p>Quote intere e margine del 5% restano attivi. Eliminando un costo cambiano anche le quantità acquistate. Le differenze rispetto alla base non sono sommabili.</p>''')
rows=[]
for k,v in [('std','Base'),('ticket','Senza 1 € per ordine'),('impact','Senza 15 pb per lato'),('slip','Senza 10 pb per stop'),('free','Senza i tre costi')]:
    z=df.loc[f'U-A_3_{k}']
    rows.append([v,pct(z.lean_cagr),n(z.lean_cagr-df.loc['U-A_3_std'].lean_cagr),pct(z.lean_dd),n(z.lean_eur)])
out.append(table('Scenario|CAGR|Δ punti|DD|Finale €',rows))
out.append('''<h2>I 22 modelli sul catalogo TR</h2><p>Ordinati per CAGR base. E0414-A è primo nella base e E0013-AO nello stress. UNICA resta il riferimento. La selezione storica e le 23 revisioni dei piani richiedono una verifica su nuove date.</p>''')
rows=[]
for z in df.query("mask==3 and attr=='std'").sort_values('lean_cagr',ascending=False).itertuples():
    p=df.loc[z.modello+'_15_std']
    rows.append([z.modello,pct(z.lean_cagr),pct(z.lean_dd),n(z.lean_eur),z.ordini,z.stop,pct(p.lean_cagr),pct(p.lean_dd)])
out.append(table('Modello|CAGR base|DD base|Finale €|Ordini|Stop|CAGR P|DD P',rows))
out.append('''<h2>Controllo dei due motori</h2><p>Il riepilogo standard di LEAN per U-A mostra 32,789% e calo 26,1% sul conto investibile di 69.564,80 €. Con l’anno e le date di ET206 il CAGR diventa 32,821%. Includendo 628,64 € di dividendi accantonati alle rispettive date, LEAN e Python danno entrambi 32,996% e calo 26,018%.</p>
<p>Su 120 confronti iniziali, 113 coincidono. In sette varianti frazionarie di X, ordini di pari controvalore cambiano priorità per arrotondamento. Lo scarto giornaliero raggiunge 404,03 €. Con precedenza all’indice di catalogo minore entro 0,0000001 €, le sette repliche aggiuntive coincidono. Nei 120 casi allineati sono stati verificati 209.040 saldi e 60.812 eseguiti per motore. Lo scarto di patrimonio resta sotto un milionesimo di euro.</p>
<details><summary>Esamina le sette divergenze originali di X</summary>''')
out.append(table('Maschera|CAGR Py|CAGR LEAN|Max scarto €|CAGR comune con spareggio',[[x.mask,n(x.python_cagr,4),n(x.lean_cagr,4),n(x.max_nav),n(df.loc[f'X_{x.mask}_stable'].lean_cagr,4)] for x in df.query("esito!='OK'").itertuples()]))
out.append('''<p class="note">Somma dei codici 2 per il margine, 4 per il tetto e 8 per l’extra sulle vendite. La maschera 4 differisce nella sequenza degli ordini.</p></details>
<p class="note">Fonte interna · ET206-R, gap206, ET207 e replica ET206-L. Nessun ordine reale. Il rendimento storico è condizionato ai piani congelati e ai prezzi simulati.</p></main></html>''')
Path('Perseo_ET206_LEAN.html').write_text(''.join(out),encoding='utf-8')
