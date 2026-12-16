"""Compact standalone Italian report, no external scripts."""
from u55 import *
from html import escape
def read(n):return pd.read_csv(O/(n+'.csv'))
def pct(n):return ('%.2f%%'%(100*n)).replace('.',',').replace('-','−')
def table(h,rows):
    return '<div class="scroll"><table><thead><tr>'+''.join('<th>'+v+'</th>' for v in h.split('|'))+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+escape(str(v))+'</td>' for v in row)+'</tr>' for row in rows)+'</tbody></table></div>'
acc=read('accounts').query("year==2022 and scenario=='base' and market=='EU'").set_index(['group','model'])
keys=[('BASE','UNICA','UNICA'),('BASE','E14','E14 · 159'),('S175','E14','S · 175'),('S191','E14','S · 191'),('BASE','LKX','Locale · 159'),('BASE','LBON','Locale + credito · 159'),('BASE','PBON','Condiviso + credito · 159'),('S175','LBON','S · 175 + credito locale'),('S191','LBON','S · 191 + credito locale')]
accounts=table('Scelta EU|CAGR|Calo max|Ordini',[(s,pct(acc.at[(g,m),'cagr']),pct(acc.at[(g,m),'mdd']),acc.at[(g,m),'orders']) for g,m,s in keys])
annual=read('years').query("year>=2022 and market=='EU'").pivot(index='year',columns=['group','model'],values='ret')
years=table('Anno|E14|S · 175|S · 191|Credito locale',[[str(i)+('¹' if i==2026 else '')]+[pct(row[k]) for k in [('BASE','E14'),('S175','E14'),('S191','E14'),('BASE','LBON')]] for i,row in annual.iterrows()])
g=read('gate');a=g[g.universe=='191'];b=g[g.universe=='D191'];assert len(a)==len(b)==58
def code(r):
    if r.changed:return 'Cambio'
    if r.calibrated:return 'Respinta'
    if pd.notna(r.challenger):return 'Storico breve'
    if r.priced:return 'Nessuna'
    return 'Inattivo'
detail=table('Mese|Proposta F7|Esito|Proposta D|Esito D',[(x.date[:7],x.challenger if pd.notna(x.challenger) else '—',code(x),y.challenger if pd.notna(y.challenger) else '—',code(y)) for x,y in zip(a.itertuples(),b.itertuples())])
c=read('selection')
cur=c.pivot(index='month',columns='group',values='other')
selection=table('Mese|E14|S · 175|S · 191',[(i,r.BASE,r.S175,r.S191) for i,r in cur.iterrows()])
reg=read('extensions')
ext=table('Ticker|ISIN|Mesi idonei S|Scelte S191',[(r.symbol,r.isin,r.eligible,int((cur.S191==r.symbol).sum())) for r in reg.itertuples()])
compar=table('Universo EU|USA|EU|TR',[[label]+[pct(read('native_'+m).query("year==2022 and bps==15 and lag==0").set_index('n').at[n,'cagr']) for m in ['USA','EU','TR']] for n,label in [('159','159'),('175','175'),('191','191'),('D159','159 · D'),('D191','191 · D')]])
stages=[('Piani mensili',58,58),('Proposte valutabili',28,40),('Margine positivo',26,37),('Dopo il filtro di rischio',23,34),('Storico sufficiente',15,27),('Sostituzioni accettate',0,2)]
bars=''.join(f'<div class="stage"><div>{label}</div><div><i style="width:{n/58*100:.3f}%"></i><b>{n}</b></div><div><i style="width:{d/58*100:.3f}%"></i><b>{d}</b></div></div>' for label,n,d in stages)
s=read('skill').query("group=='BASE' and left=='LBON' and right=='LKX'")
bt=read('bands').query("family=='loss_reduction' and block==6")
credit=table('Mercato|Riduzione errore|Intervallo simultaneo 95%',[(r.market,pct(r.skill),pct(v.low)+' / '+pct(v.high)) for r in s.itertuples() for v in bt.itertuples() if v.comparison.startswith(r.market+'_')])
html="""<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Perseo · Le scelte europee</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f3f5f4;color:#142e40;font:16px/1.53 system-ui,sans-serif}
article{max-width:880px;margin:auto;background:white;padding:clamp(16px,4vw,48px)}
header,nav{display:flex;justify-content:space-between;flex-wrap:wrap;gap:8px}header{font:700 12px monospace;letter-spacing:1px;color:#007469;border-bottom:1px solid #c8d6d7;padding-bottom:15px}
h1,h2,h3{line-height:1.13;text-wrap:balance;letter-spacing:-.03em}h1{font-size:clamp(29px,5vw,47px);max-width:680px}h2{font-size:clamp(22px,3vw,30px);margin-top:0}section{border-top:1px solid #ccd8d8;margin-top:30px;padding-top:26px}p{margin:14px 0}
a,summary{color:#006b62;font-weight:650}summary{cursor:pointer}details{margin:15px 0}nav{justify-content:flex-start;column-gap:20px;font-size:14px}small,footer{display:block;color:#526772;font-size:13px;margin:9px 0}footer{margin-top:30px}aside{background:#e7f4ef;border-left:4px solid #08786d;padding:15px;margin:18px 0}.scroll{overflow-x:auto;margin-top:12px}
table{width:100%;border-collapse:collapse;font-size:clamp(11px,1.8vw,14px);font-variant-numeric:tabular-nums}td,th{text-align:right;padding:9px 6px;border-bottom:1px solid #dfe7e7}td{white-space:nowrap}td:first-child,th:first-child{text-align:left;white-space:normal}th{background:#17384b;color:white}tr:nth-child(even){background:#f3f7f7}h3{margin-top:24px}header span{white-space:nowrap}.stage{display:grid;grid-template-columns:38% 31% 31%;font-size:clamp(11px,2vw,15px);border-bottom:1px solid #e3eaeb;padding:10px 0}.stage>div{position:relative;align-self:center}.stage i{display:block;height:10px;margin:0;background:#17384b}.stage>div:nth-child(3) i{background:#008775}.stage>div:not(:first-child){padding-right:30px}.stage b{position:absolute;right:4px;top:50%;transform:translateY(-50%)}.stage.head{font-weight:700;color:#006b62}footer a{overflow-wrap:anywhere}
@media print{body{background:white}article{padding:0}details,nav{display:none}table,.stage,h2,h3{break-inside:avoid}h2,h3{break-after:avoid}}
</style>
<article><header><span>PERSEO / ET55–58C</span><span>16 DIC 2026</span></header>
<h1>Perché F7 conferma sempre la coppia europea?</h1>
<p>Con 32 ETF in più, il modello ordina meglio i titoli già presenti. Ma in 58 mesi soltanto una nuova linea arriva alla verifica finale. La proposta riguarda XMLH a settembre 2023. Quel mese il fondo ha reso 8,31 punti meno del titolo che avrebbe sostituito, prima delle difese.</p>
<aside><strong>Mantenere UNICA invariata.</strong> Con il catalogo ampliato a 191 strumenti, la scelta alternativa del secondo ETF porta la crescita annua dal 26,81% del test a 175 al 22,86%. Il credito resta utile da verificare separatamente.</aside>
<nav><a href="#f">Le decisioni</a><a href="#c">I rendimenti</a><a href="#m">Gli altri panieri</a><a href="#b">Il credito</a></nav>
<section id="f"><h2>Da 58 piani a zero cambi</h2>
<p>F7 può sostituire uno dei due titoli di U109, anche il favorito. I numeri indicano in quanti mesi si supera ogni passaggio con 191 strumenti. D usa i requisiti dei soli modelli giornalieri a 21 sedute.</p>
<div class="stage head"><div>Passaggio</div><div>Originale</div><div>Solo D</div></div>@@BARS@@
<p>Nel percorso originale, 31 piani superano il controllo iniziale. Tre non hanno abbastanza storia per stimare il rendimento delle coppie. Dei 28 restanti, 25 contengono almeno uno dei nuovi ETF tra i candidati. In 17 mesi una nuova linea ha un margine previsto positivo e in 11 supera anche il vincolo sul calo. Solo una si classifica prima dopo questi filtri.</p>
<p>Su tutte le 15 proposte calibrabili la probabilità massima è 45,52%, sotto la soglia del 50%. Anche il vantaggio medio previsto dopo la correzione è negativo per ciascuna. A posteriori soltanto cinque delle 15 avrebbero migliorato la coppia equiponderata, al netto del costo stimato di sostituzione.</p>
<h3>Perché si perde tutto il 2025</h3>
<p>Il 5 dicembre 2023 sono disponibili 10 chiusure su 159 in EU e 13 su 1.848 in TR. Alla prima data di dicembre 2024 il calcolo a 252 sedute incontra quel vuoto. L’assenza di un mese comune coinvolge il filtro di disponibilità di 96 specifiche. Si somma ad altri vincoli su date e titolari. Nel 2025 F7 non valuta alcun cambio. La negoziazione simulata del piano di base prosegue.</p>
<p>D recupera sette mesi nel 2025 con 191 ETF. Le sue uniche due sostituzioni nell’intero periodo avvengono a febbraio e giugno 2023, per effetto della diversa storia di stima. Il confronto non isola il solo buco del 2023.</p>
@@D1@@
</section><section id="c"><h2>Quale secondo ETF sceglie la strategia?</h2>
<p>Il ramo S conserva il favorito di E14 e sceglie il secondo per forza relativa e correlazione. La base include 159 ETF. Le estensioni a 175 e 191 ammettono anche esposizioni internazionali, con quotazione europea. I confronti locali e condivisi cambiano il peso del secondo ETF.</p>
@@ACC@@
<small>Crescita annua composta netta dei costi simulati. Il calo massimo è misurato alle aperture. Le righe a 159 comprendono anche i due riaddestramenti F7 che hanno confermato tutti i titolari europei.</small>
<p>Con S191 i nuovi ETF selezionati passano da 6 a 13. VVSM scende da 21 a 8 mesi e USPY da 8 a zero. Il secondo ETF supera quello rimosso in 26 sostituzioni su 53, contro 27 su 48 con S175. Senza VVSM e USPY S191 rende il 22,80% annuo. Escludendo anche cinque alternative settoriali si arriva al 26,70%, ma lo scarto cumulato su E14 diventa negativo togliendo i tre mesi più favorevoli.</p>
<h3>Rendimenti per anno</h3>@@ANNUAL@@<small>¹ Il 2026 comprende dieci mesi. La colonna del credito usa i titolari originali e l’apprendimento locale.</small>
@@D2@@@@D3@@
</section><section id="m"><h2>L’effetto sui modelli condivisi</h2>
<p>Su 47 date comuni la correlazione media di rango fra previsione Ridge e rendimento del ciclo sale da 0,043 a 0,066 sui titoli europei preesistenti. La variazione è descrittiva. I nuovi esempi EU entrano anche nelle stime USA e TR.</p>
@@OTHER@@
<small>CAGR sul conto storico F7 da gennaio 2022. Questo conto ha pesi e difese propri. I risultati si confrontano tra le righe della stessa tabella.</small>
<p>Con 191 strumenti cambiano tre piani negli USA e due in TR. In Europa il risultato si ripete fino all’ultima cifra perché le due identità non cambiano. La variante giornaliera peggiora il CAGR europeo di 0,78 punti.</p>
</section><section id="b"><h2>Credito e inflazione</h2>
<p>Abbiamo aggiunto tre rapporti a 21 sedute al modello locale di ogni mercato. HYG/LQD, LQD/IEF e TIP/IEF riflettono anche differenze di scadenza e sensibilità ai tassi. Un valore positivo nella tabella segnala meno errore nell’assegnazione del peso.</p>
@@CREDIT@@
<p>In EU il contributo al CAGR locale è +0,23 punti. L’errore di probabilità sale dello 0,20% e quello sul vantaggio previsto dello 0,60%. Rispetto al modello condiviso con credito, l’errore di allocazione del modello locale è maggiore del 32,28%. Con S175 e S191 il credito aumenta l’errore dell’1,43% e dell’1,75%.</p>
<aside><strong>Prossima verifica.</strong> Tenere fisso lo storico di stima e modificare solo il requisito di disponibilità alla data della decisione. Confrontare i due criteri a parità di proposte e controllare il trasferimento di errori tra mercati.</aside>
</section>
<footer><strong>Metodo e fonti</strong><p>Gennaio 2022 – ottobre 2026, 58 mesi dopo 24 mesi di avvio. Ultima valorizzazione il 2 novembre 2026. Capitale iniziale di 10.000 unità, 15 punti base per lato e 1 per ordine, prima delle imposte. Controlli con 12.000 ricampionamenti a blocchi di sei mesi, sensibilità tre e dodici. Nessun vantaggio economico primario dimostrato al 95%. Storico già esplorato. Composizione, rettifiche, prezzi eseguibili e sequenza intragiornaliera non certificati.</p>
<p>Archivi privati Perseo M4–6, Q, ET12–14, ET20 ed ET46. Indicatori derivati da Bigdata.com, acquisiti il 15 dicembre 2026. <a href="@@URL@@">Metodi, codice e risultati su Test</a>. Studio storico di ricerca, nessun ordine reale. Le simulazioni non garantiscono rendimenti futuri.</p></footer></article></html>"""
def details(label,v):return '<details><summary>'+label+'</summary>'+v+'</details>'
for k,v in dict(BARS=bars,D1=details('Controlla le 58 decisioni di F7',detail),ACC=accounts,ANNUAL=years,D2=details('Confronta le seconde scelte mese per mese',selection),D3=details('Esamina i 32 ETF aggiunti',ext),OTHER=compar,CREDIT=credit,URL='https://github.com/AM1975MA/Test/tree/research/perseo-et-20261214/research/perseo_20261124/et/et55').items():
    html=html.replace('@@'+k+'@@',v)
assert '@@' not in html
(E/'Perseo_ET55-58C_Europa.html').write_text(html,encoding='utf-8')
