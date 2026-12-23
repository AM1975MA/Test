from pathlib import Path
import pandas as pd,numpy as np,html
R=Path('eq15')
d=pd.read_csv(R/'annuali.csv');d=d[d.conto=='P']
m=pd.read_csv(R/'mensili.csv')
pr=pd.read_csv(R/'panieri.csv')
aux=pd.read_csv(R/'altre_serie.csv')
tr=['H','K','C','A']
names=['Storica','Fissa¹','Ristima C','Autonoma A']
colors=['#084780','#098277','#b76013','#874996']
def pct(x):
 return ('%.2f%%'%(x*100)).replace('.',',').replace('-','−')
def money(x):return format(x,',.0f').replace(',','.')+' €'
def table(headers,rows):
 return '<div class="scroll"><table><thead><tr>'+''.join('<th>'+v+'</th>' for v in headers)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+str(c)+'</td>' for c in r)+'</tr>' for r in rows)+'</tbody></table></div>'
def chart(a,s):
 data=[np.r_[10000,a[a.ramo==k].saldo] for k in tr]
 size=len(data[0]);mx=np.ceil(max(max(v) for v in data)/10000)*10000
 x=lambda i:65+650*i/(size-1)
 y=lambda v:230-210*v/mx
 z='<svg viewBox="0 0 740 269" role="img" aria-label="Patrimonio mensile dei quattro conti in euro">'
 for val in np.arange(0,mx+1,10000):
  z+=f'<path d="M65 {y(val)}H715" stroke="#d3dfe4"/><text x="54" text-anchor="end" y="{y(val)+5}">{int(val/1000)}k</text>'
 for i in range(0,size,12):
  z+=f'<text x="{x(i)}" y="253" text-anchor="middle">{2020+(i+s)//12}</text>'
 if not s:z+=f'<path d="M{x(48)} 16V232" stroke="#72818c" stroke-dasharray="4 4"/>'
 for k,v in reversed(list(enumerate(data))):
  points=' '.join(f'{x(i):.2f},{y(p):.2f}' for i,p in enumerate(v))
  z+=f'<polyline points="{points}" stroke="{colors[k]}" fill="none" stroke-width="2.6" stroke-linejoin="round"><title>{names[k]} · {money(v[-1])}</title></polyline>'
 return z+'</svg>'
def panel(model,start):
 q=d[(d.modello==model)&(d.partenza==start)&d.ramo.isin(tr)]
 a=m[(m.modello==model)&(m.partenza==start)]
 b=q.pivot(index='periodo',columns='ramo',values='rendimento')
 rows=[[p+(' *' if p=='2026' else ''),*[pct(b.loc[p,t]) for t in tr]] for p in b.index if '-' not in p]
 ix='24-26' if start else '20-26'
 last=q[q.periodo==ix].set_index('ramo')
 rows.append(['CAGR',*[pct(last.loc[t,'cagr']) for t in tr]])
 rows.append(['Calo massimo',*[pct(last.loc[t,'dd']) for t in tr]])
 rows.append(['Finale',*[money(last.loc[t,'finale']) for t in tr]])
 z=pr[(pr.modello==model)&(pr.partenza==start)&(pr.periodo==ix)].set_index(['ramo','stress'])
 rows.extend([[name,*[pct(z.loc[(t,sc),field]) for t in tr]] for name,sc,field in [('Mediana 90',0,'mediana'),('CAGR stress',3,'catalogo'),('Mediana stress',3,'mediana')]])
 s=table(['Periodo']+names,rows)
 legend=''.join(f'<b style="color:{c}">● {n}</b>' for c,n in zip(colors,names))
 g=a.pivot(index='mese',columns='ramo',values='rendimento')
 return f'<div class="panel" id="{model}{start}"><h3>{model} · da gennaio {2024 if start else 2020}</h3>'+s+'<p class="note">* Dieci mesi. La mediana riguarda il CAGR dei 90 panieri. I cali massimi sono misurati alle aperture. Per UNICA i rami storica e fissa coincidono.</p><div class="legend">'+legend+'</div>'+chart(a,start)+'<details><summary>Rendimenti mensili · '+str(len(g))+' mesi</summary>'+table(['Mese']+names,[[p,*[pct(row[t]) for t in tr]] for p,row in g.iterrows()])+'</details></div>'
s="""<!DOCTYPE html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Perseo · EQ15 | Verifica annuale</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f0f4f6;color:#152f43;font:16px/1.53 system-ui,sans-serif}main{max-width:980px;margin:auto;padding:18px}header,section{background:white;border:1px solid #d5dfe6;margin:14px 0;padding:clamp(16px,4vw,36px);border-radius:14px}header{color:white;background:#103448}h1{font-size:clamp(26px,4vw,38px);line-height:1.13;margin:14px 0}h2{font-size:24px;line-height:1.25;margin:0 0 16px}h3{margin:20px 0 8px}p{margin:10px 0}small{font-weight:700;letter-spacing:1.4px;color:#90e0cb}table{width:100%;border-collapse:collapse;font-size:15px;white-space:nowrap;font-variant-numeric:tabular-nums}th,td{padding:9px 10px;text-align:right;border-bottom:1px solid #e0e7eb}td:first-child,th:first-child{text-align:left;font-weight:650}th{background:#e8f1f3}tr:hover{background:#f0f7f6}.scroll{overflow:auto}select{font:inherit;color:#123545;padding:9px;background:#fff;border:1px solid #8da7b7;border-radius:6px;max-width:100%}.filters,.legend{display:flex;flex-wrap:wrap;gap:12px}.legend{font-size:14px;margin:18px 0 6px}svg{width:100%;font-size:14px;fill:#415664}.note,footer{font-size:14px;color:#486270}summary{cursor:pointer;font-weight:650;padding:12px 0;color:#074d67}details{border-top:1px solid #d8e1e6;margin-top:12px}aside{background:#fff5da;padding:13px;border-left:4px solid #c98424;margin:14px 0}a{color:#106490}header p{color:#deecf2}.byyear p{margin:0 0 13px}.byyear strong{color:#085f61}@media(max-width:600px){main{padding:4px}th,td{padding:8px 5px}table{font-size:12px}section,header{padding:12px}h2{font-size:21px}}@media print{body{background:white}header,section{border:0}header,header p,small{color:#123!important;background:white}.filters{display:none}.panel{break-inside:avoid}.scroll{overflow:visible}}
</style><main><header><small>PERSEO &nbsp; / &nbsp; EQ15 &nbsp; / &nbsp; 23 DIC 2026</small><h1>Il 57,63% di X si riproduce. Quanto dipende dal periodo?</h1>
<p>Con 10.000 € il 2 gennaio 2024, il conto prudente storico chiude a 36.314 € il 2 novembre 2026. Nei quattro anni precedenti gli stessi piani storici, con i moduli attivi all’epoca, rendono il 4,71% annuo. Il rendimento composto sull’intera storia è del 23,73% annuo.</p></header>
<section><h2>Due partenze, stesso conto prudente TR</h2>
<p>Il confronto usa importi annui effettivi e CAGR per i periodi pluriennali. Cambiando partenza, il conto riparte da liquidità. Le previsioni restano quelle della rispettiva prova.</p>
<div class="filters"><select aria-label="Strategia" id="model"><option>X</option><option>UNICA</option><option>UO</option></select><select id="start" aria-label="Partenza"><option value="0">Dal 2020 · 82 mesi</option><option value="48">Dal 2024 · 34 mesi</option></select></div>"""
s+=''.join(panel(b,h) for b in ['X','UNICA','UO'] for h in [0,48])
s+="""
<aside>¹ Fissa indica il freno, i pesi DIN e gli avvisi O_7 di gennaio 2024 applicati alle coppie e alle date storiche. Prima del 2024 usa informazioni future. Il 2022–23 entra nella stima. Anche il 2024–26 è già stato studiato. Nessun periodo costituisce una conferma indipendente.</aside>
<details open><summary>Cosa cambia fra le quattro colonne</summary>
<p><b>Storica H.</b> Decisioni originali ET201, conto EQ11. Dal 2024 replica EQ10 con il capitale iniziale ripristinato. X e UO coincidono con UNICA nel 2020–21. Nel 2022–23 X usa DIN neutra e le sue protezioni, UO resta uguale a UNICA. Dal 2024 DIN viene aggiornata trimestralmente e O_7 mensilmente.</p>
<p><b>Fissa K.</b> Il freno usa i parametri archiviati. Per i moduli mancanti una sola ricostruzione delle stime in vigore a gennaio 2024, poi parametri bloccati. Gli ultimi esiti erano del 5 dicembre 2023 per DIN e del 27 dicembre per O_7. Le previsioni replicano gli originali, con scarto massimo zero su 91 universi per i quattro piani del trimestre DIN e per le tre letture di gennaio O_7. UO usa solo gli avvisi con UNICA. Resta datata la selezione a monte, inclusi i piani F7.</p>
<p><b>Ristima C.</b> EQ12 conserva priorità U109, graduatorie e calendario storici, ricostruendo da inizio storico F7, pesi e difese. <b>Autonoma A.</b> EQ12 cambia anche il selettore e il calendario. Usa prima momentum a 63 sedute, poi U19 e infine M5. Non condivide neppure un ETF con C in 65 mesi su 82.</p></details></section>
<section><h2>Due scelte di F7 spiegano gran parte dello scarto</h2>
<p>Con ripartenza a gennaio 2024, X storica e C scelgono coppie diverse in due finestre. Le due righe confrontano i rendimenti mensili dei portafogli completi, con gli stessi 10.000 € iniziali.</p>"""
s+=table(['Mese','Scelta storica','Scelta C','Storica','C'],[['Set 2025','VanEck Gold Miners','WisdomTree Cybersecurity','16,86%','6,66%'],['Lug 2026','VanEck Medical Robotics','VanEck Semiconductor','−3,28%','−9,94%']])
s+='<p>Nel ramo C ho sostituito le sole decisioni nei tratti divergenti che iniziano il 3 settembre 2025 e il 2 luglio 2026. Il piano intero comprende anche pesi, avvisi e modalità di rischio.</p>'
s+=table(['Intervento su X dal 2024','CAGR','Finale'],[['C originale','47,02%','29.803 €'],['Piano storico di settembre','51,87%','32.679 €'],['Piano storico di luglio','50,45%','31.821 €'],['Entrambi i piani storici','55,36%','34.852 €'],['Solo i due ETF storici¹','55,50%','34.941 €'],['Storica completa','57,63%','36.314 €']])
s+="""
<p class="note">¹ Il titolo storico occupa lo stesso posto del titolo sostituito. Pesi e modalità restano quelli di C e gli avvisi seguono la posizione. La simulazione recupera circa l’80% dello scarto di CAGR. Effetti non additivi. Le sostituzioni sono state scelte dopo aver visto i risultati.</p>
<p>Le 91 rettifiche del catalogo Q contano meno in questa prova. Togliendole dalla griglia dei segnali del conto e ricalcolando le distanze di stop, a piani storici invariati, il CAGR di X passa dal 57,63% al 56,96%. Non è stato ricalcolato il ranking senza rettifiche.</p></section>
<section class="byyear"><h2>Come leggere i sette anni di X</h2>
<p><strong>2020</strong> · La strategia storica è ancora UNICA. Il +11,66% del test fisso usa parametri futuri e resta sotto il +13,09% storico.</p>
<p><strong>2021</strong> · Il test fisso sale del 6,64%, contro l’1,20% storico. A perde il 9,17%. L’autonomia del selettore incide già prima del periodo di forte crescita.</p>
<p><strong>2022</strong> · Storica −6,88%, C +0,09%, fissa +2,30%. È l’anno che favorisce di più il modello fisso rispetto alla versione storica e rientra nel suo addestramento. A perde il 23,24%.</p>
<p><strong>2023</strong> · A è la migliore sul catalogo con +23,89%, seguita da C con +20,34%. Il risultato non recupera le perdite dei tre anni precedenti di A.</p>
<p><strong>2024</strong> · Storica, fissa e C guadagnano tra il 23,76% e il 26,63%. A perde il 2,30%. Con capitale azzerato e reintegrato a 10.000 € la classifica non cambia.</p>
<p><strong>2025</strong> · Il divario si concentra a settembre. Con il conto continuo la fissa guadagna il 47,87%, molto vicina al 48,23% storico. La C si ferma al 34,03%.</p>
<p><strong>2026, gennaio–ottobre</strong> · Il +89,88% storico supera del 12,23 punti la fissa. A febbraio X e UNICA divergono molto, a luglio pesa la diversa coppia F7. Anche A guadagna il 45,24%.</p></section>
<section><h2>Quanto è solido il risultato?</h2>
<p>Sul periodo completo la fissa batte la storica in 48 panieri su 90. Con partenza a gennaio 2024 ne batte 6 su 90, con stress congiunto 10. La differenza fra i rendimenti logaritmici annualizzati di fissa e storica nei 34 mesi è di −2,34 punti, con intervallo simultaneo al 95% da −7,03 a +2,34. I panieri condividono strumenti e date.</p>
<p>A febbraio 2026, ripartendo dal 2024, X storica guadagna il 23,47% e UNICA perde lo 0,77%. Sul totale dei 34 mesi X chiude con il 15,74% di capitale in più. Escludendo quel mese dai rendimenti composti, il vantaggio si trasforma in uno svantaggio del 6,99%. Togliendo anche aprile 2025 e giugno 2024 si arriva a −15,00%. Sono esclusioni contabili, senza simulare percorsi alternativi.</p>
<p><b>Decisione di ricerca.</b> Conservare la catena storica e verificare F7 sulle due date, con le informazioni allora disponibili. Tenere H149 come esperimento di selezione a pesi uguali. Mantenere UNICA come riferimento e X come candidata.</p></section>
<section><h2>Controlli separati</h2>"""
for area in ['USA','EU','TR','TR-P']:
 g=aux[aux.area==area].copy()
 if area!='TR-P':g=g[g.modello=='X']
 g['anno']=g.dal.str[:4];g=g.pivot(index='anno',columns='modello' if area=='TR-P' else 'ramo',values='rendimento')
 cols=['AF','U109','F7','H149','XM','X'] if area=='TR-P' else ['ET201','C','A']
 s+='<details><summary>'+('TR prudente · selezione EQ14' if area=='TR-P' else area+' · X a quote frazionarie')+'</summary>'+table(['Anno']+cols,[[y,*[pct(row[t]) if pd.notna(row[t]) else '—' for t in cols]] for y,row in g.iterrows()])+'</details>'
s+="""
<p class="note">ET201 parte nel 2024. C e A di EQ13T proseguono dal 2020, in USD per USA e in EUR per EU e TR, a prezzi rettificati senza vincolo di volume. EQ14 usa il conto prudente. AF è la coppia autonoma, U109 quella iniziale storica, F7 quella successiva, H149 gli equivalenti dei leader USA su 149 titoli, tutte a pesi uguali. XM è X mensile, X include le revisioni.</p>
<details><summary>Costi, controlli e limiti</summary><p>TR P usa aperture nominali Xetra, quote intere, dividendi lordi separati, acquisti entro l’1% del volume mediano precedente su 20 sedute, 5% di margine e 50 punti base aggiuntivi sulle vendite oltre il 5% della mediana. Un euro per ordine più 15 punti base per lato e 10 aggiuntivi sugli stop. Stress con una seduta di ritardo, 30 punti per lato e 20 sugli stop. Escluse imposte e liquidazione finale. Intervalli su 10.000 ricampionamenti circolari di 6 mesi, simultanei su nove contrasti per finestra.</p>
<p>La griglia storica TR coincide con l’impronta EQ11. Su 2.256 conti confrontabili sono stati verificati i saldi mensili e 975.345 eseguiti. Le simulazioni non certificano la disponibilità degli ETF sul broker o l’eseguibilità reale. Cinque ordini di X storica su 509 superano il volume riportato, inclusi quattro a volume zero. Il catalogo è retrospettivo. Gli anni 2020–21 precedono l’operatività italiana nel periodo considerato.</p></details></section>
<footer>Perseo ETF · EQ15 · Simulazioni di ricerca · <a href="https://github.com/AM1975MA/Test/blob/26fac4bf9c99ddad85e028850c524d3301d940f6/research/perseo_20261124/equity/eq15/PIANO.md">Piano</a> · <a href="https://github.com/AM1975MA/Test/blob/4fc45a42b8b83ace6aeb0ca3137eebb638880eb6/research/perseo_20261124/equity/eq15/controllo.md">Integrazione</a></footer></main>
<script>const model=document.querySelector('#model'),start=document.querySelector('#start');function show(){for(const p of document.querySelectorAll('.panel'))p.hidden=p.id!==model.value+start.value}model.onchange=start.onchange=show;show()</script></html>"""
Path('../Perseo_EQ15.html').write_text(s.replace('supera del 12,23 punti la fissa','supera la fissa di 12,23 punti'))
