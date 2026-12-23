from pathlib import Path
import pandas as pd
def read(n):return pd.read_csv("s5/"+n+".csv")
def fmt(v,k=2):return '—' if pd.isna(v) else f'{v:,.{k}f}'.replace(',',' ').replace('.',',')
def num(v):return fmt(v,0)
def table(columns,rows):
    return '<div class="scroll"><table><thead><tr>'+''.join('<th>'+s+'</th>' for s in columns.split('|'))+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+s+'</td>' for s in r)+'</tr>' for r in rows)+'</tbody></table></div>'
s=read('summary');b=read('baskets');a=read('annual');c=read('matched');z=read('bands')
html="""<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Perseo · L04S5 · Le inversioni del segno</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f6f5ee;color:#153646;font:17px/1.53 system-ui,sans-serif}
main,header>div,footer{max-width:970px;margin:auto;padding:28px 22px}header{background:#113442;color:white}header>div{padding-block:44px}
small{font-size:.77rem;letter-spacing:.09em;font-weight:650}header small{color:#9eebd4}header p{max-width:740px;color:#d4ede8;margin-bottom:0}
h1,h2{font:normal clamp(39px,5.3vw,60px)/1.07 Georgia,serif;margin:20px 0}h2{font-size:32px;margin-top:34px}
.scroll{overflow:auto}table{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums;background:white;font-size:15px;white-space:nowrap}td,th{padding:10px 11px;text-align:right;border-bottom:1px solid #dfe4dd}th{background:#e1ece7}th:first-child,td:first-child{text-align:left}tr:hover td{background:#f6efe0}
button{border:1px solid #41655f;color:#163d42;background:transparent;padding:10px 22px;border-radius:22px;font:inherit;cursor:pointer;margin:4px}button[aria-pressed=true]{background:#136758;color:white}
.note,details,footer{font-size:15px;color:#42606c}summary{cursor:pointer;font-weight:700;padding:12px 0}
details{border-bottom:1px solid #bfd2ce}a{color:#126554}.callout{border-left:4px solid #be633e;padding:12px 16px;background:#fff}
.bar{margin:6px 0;height:12px;width:100%;background:#e7e6dd}.bar i{display:block;height:100%;background:#177463}.bar i.red{background:#b24b31}
.grid{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin-top:22px}.grid div{background:white;padding:16px}.grid b{display:block;font:normal 37px Georgia,serif}.grid div:last-child{background:#e4ebe4}
@media(max-width:590px){.grid{grid-template-columns:1fr}.grid b{display:inline;font-size:27px;margin-right:10px}main{padding:18px 14px}td,th{font-size:14px;padding:8px}button{padding:8px 18px}}
@media print{section[hidden],details>*{display:block!important}section{break-before:page}button{display:none}body{font-size:13px}td,th{font-size:12px;padding:5px}}
</style>
<header><div><small>PERSEO ETF　/　L04S5　·　23 DIC 2026</small><h1>Il filtro corregge più errori<br>ma perde le inversioni</h1>
<p>Su Trade Republic, il filtro adattivo riduce i cambi dannosi da 148 a 95. L’accuratezza bilanciata scende dal 59,89% al 56,97%. Conserviamo il settore come riferimento di ricerca.</p></div></header>
<main><small>34 RINNOVI PER MERCATO　·　GEN 2024 – OTT 2026</small>
<h2>Quando il verso cambia davvero</h2><p>Nel decile A2 di TR confrontiamo la seconda previsione sulle stesse 1.436 coppie di movimenti estremi. Il filtro D guadagna terreno quando il verso si ripete. Il costo delle inversioni mancate supera quel guadagno.</p>
<div class="grid"><div><b>+111</b> segni corretti a verso stabile</div><div><b>−155</b> segni corretti nelle inversioni</div><div><b>−44</b> segni corretti in totale</div></div>
<p class="note">Conteggio grezzo supplementare. La misura primaria del segno è l’accuratezza bilanciata (BA) su tutti gli estremi, con pesi uniformi per data, famiglia e linea.</p>
<h2>Confronto per mercato</h2>
<nav aria-label="Mercato">"""
markets=['TR','USA','EU']
for m in markets:html+=f'<button onclick="showMarket(this)" aria-pressed="{str(m=="TR").lower()}">{m}</button>'
html+='</nav>'
for m in markets:
    f=s[s.m==m];g=f[f.g=='A2_dec'].set_index('method');d=g.loc['D'];r=g.loc['S'];j=b[(b.m==m)&(b.g=='A2_dec')&(b.method=='D')].iloc[0]
    html+='<section id="'+m+'"><h3>'+m+' · Decile A2 di ampiezza prevista</h3>'
    html+=f'<p>{num(d.n)} segnali, {num(d.valid)} esiti disponibili, {num(d.ext)} estremi. Fra le {num(d.ext_pairs)} coppie estreme, {num(d.stable)} conservano il verso e {num(d.reversed)} lo invertono.</p>'
    for x,y in [('Settore S',r),('Filtro D',d)]:
        html+=f'<b>{x} · {fmt(y.BA)}%</b><div class="bar"><i class="{"" if x=="Settore S" else "red"}" style="width:{y.BA}%"></i></div>'
    html+='<p class="note">Accuratezza bilanciata su scala 0–100%. Per le tabelle ampie scorri lateralmente.</p>'
    html+=table('Previsione|BA %|Danni|Recuperi|Inversioni esatte|Brier',[[name,fmt(y.BA),num(y.harm),num(y.fix)+' / '+num(y.errors),num(y.exact)+' / '+num(y.reversed),fmt(y.Brier,5)] for name,k in zip(['Settore S','Filtro D','Bayes senza reset','Miscela fissa','Zona H20','Conferma W','Ultimo verso U'],['S','D','K','M','H20','W','U']) for y in [g.loc[k]]])
    html+=f'<p class="note">A verso stabile, un danno trasforma un segno corretto in un errore, un recupero fa il contrario. Ogni metodo parte dai propri errori. Un’inversione esatta richiede entrambi i segni corretti. Un Brier più basso indica minore errore probabilistico.</p><p class="callout"><b>{int(j.meet)} panieri su 90</b> rispettano tutti i margini puntuali. D supera S per BA in {int(j.betterBA)} su 90. Differenza mediana di BA {fmt(j.dBA)} punti. I panieri si sovrappongono.</p>'
    html+='<h3>Stesso punto di partenza, secondo segno corretto</h3>'
    t=c[(c.m==m)&(c.scope=='all')&(c.L==6)]
    html+=table('Caso|Coppie|S|D|Saldo',[[name,num(x.n),num(x.S),num(x.D),f'{int(x.D-x.S):+d}'] for name,x in zip(['Stabile, S era giusto','Stabile, S era errato','Inversione','Totale'],t.itertuples())])
    html+='<p class="note">Diagnosi aggiunta dopo la prima analisi. Al momento del segnale la direzione futura è sconosciuta.</p>'
    html+='<details><summary>Probabilità dei tre eventi</summary>'+table('Brier per evento|S|D',[[n,fmt(r[k],5),fmt(d[k],5)] for n,k in zip(['Prosecuzione','Inversione','Correzione'],['BP','BI','BC'])])+f'<p>La prima previsione è sempre S per definire gli eventi. Il verso precedente è già noto in {num(d.known)} coppie su {num(d.ext_pairs)}. Se manca, il modello integra la probabilità di entrambi i versi.</p></details>'
    html+='<details><summary>Incertezza e cinque condizioni di verifica</summary>'+table('D meno S|Scarto|Banda 3 mesi|Banda 6 mesi|Superata',[[n,fmt(v.estimate.iloc[0],k)]+[fmt(x.lo,k)+' / '+fmt(x.hi,k) for x in v.itertuples()]+['Sì' if v.passes.all() else 'No'] for n,t in zip(['BA','Danni','Inversioni esatte','Recuperi','Brier'],['BA','H','E','Ceff','Brier']) for v in [z[(z.m==m)&(z.metric==t)]] for k in [5 if t=='Brier' else 2]])+'<p>Scarti in punti percentuali tranne Brier. Danni e Brier devono scendere. BA deve perdere meno di 2 punti, inversioni esatte e recuperi meno di 5. Verifica sui valori puntuali, omettendo ciascun anno e con 10.000 ricampionamenti a blocchi per lunghezza, bande simultanee al 95% per le cinque misure.</p></details>'
    html+='<details><summary>Accuratezza per anno e perimetro</summary>'
    df=a[(a.m==m)&(a.g=='A2_dec')]
    html+=table('Anno A2|BA S %|BA D %',[[str(yr)]+[fmt(df.loc[(df.year==yr)&(df.method==k),'BA'].iloc[0]) for k in ['S','D']] for yr in [2024,2025,2026]])
    html+=table('Perimetro|BA S %|BA D %|Coppie estreme',[[name,fmt(v.loc['S','BA']),fmt(v.loc['D','BA']),num(v.loc['S','ext_pairs'])] for name,k in zip(['Catalogo','Comune ORIG','Decile ORIG','Primi dieci ORIG','F7'],['cat','common','O_dec','O_10','F7']) for v in [f[f.g==k].set_index('method')]])+'</details></section>'
html+="""<h2>Come sono state fatte le previsioni</h2>
<p>Ogni mese, prima dell’apertura, il filtro stima quanto il mercato tenda a proseguire, a invertire o a non favorire nessuno dei due versi. Pesa questi tre stati con gli esiti già chiusi. La possibilità di ripartire da una distribuzione neutra riduce il peso dei mesi lontani.</p>
<p>Si valuta il segno dei movimenti di almeno il 3% in venti sedute. Il settore e il filtro usano la stessa soglia storica di rialzo. Dopo un’assenza si riparte dal settore. H20 conserva il segno nella zona di incertezza della media settore–residuo. W lo conserva quando il settore è debole e il residuo discorde.</p>
<p class="callout">Nessun mercato supera tutte le verifiche. La crescita sul decile USA non si estende al catalogo completo. In EU il filtro peggiora anche sul decile. Nessuna modifica operativa.</p>
<p class="note">I dati storici sono già stati usati nello sviluppo. Le selezioni con esito mancante non entrano nella valutazione. Le serie ricostruite possono differire dai dati disponibili all’epoca. La cronologia controllata non dimostra causalità economica. Nessun calcolo di rendimento di portafoglio.</p></main>
<footer><a href="https://github.com/AM1975MA/Test/blob/c621599bb611cf3fd90c39e0fb30a0e5c6b22644/research/perseo_20261124/et/l04s5/PIANO.md">Piano iniziale</a>　·　<a href="https://github.com/AM1975MA/Test/commit/ed6236d808e409798a5416a3ebc013e29de67e09">Previsioni congelate</a>　·　<a href="https://github.com/AM1975MA/Test/commit/1c473a8c2d6901f435a372ebdef7a9cfe95f6efd">Controllo indipendente</a></footer>
<script>function showMarket(b){document.querySelectorAll('section').forEach(s=>s.hidden=s.id!==b.textContent);document.querySelectorAll('button').forEach(x=>x.setAttribute('aria-pressed',String(x===b)))}showMarket(document.querySelector('button'))</script></html>"""
Path('Perseo_L04S5.html').write_text(html)
