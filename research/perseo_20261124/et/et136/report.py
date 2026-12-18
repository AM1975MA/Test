"""Portable ET136 tables, conditional on the same ten candidates."""
from pathlib import Path
import pandas as pd,numpy as np
from html import escape
P=Path('et136')
def read(path):return pd.read_csv(P/path,float_precision='round_trip')
s=read('out/summary.csv')
mks=['USA','EU','TR']
names=['USA','Europa','Trade Republic']
methods=['R','I','Q','P','T','B','U','A']
b=read('b/summary.csv')
bas=s.query("sample=='main' and model=='random'").copy()
bas=bas.assign(high=.2,low=.2,mid=.6,tails=.4,net=0.)[b.columns]
c=pd.concat([b,bas],ignore_index=True)
assert len(c)==27 and len(s)==243
ext=c[['market','model','low','mid','tails','net']].assign(sample='main')
exp=s.merge(ext,how='left',on=['market','model','sample'],validate='1:1')
translate=dict(market='paniere',sample='campione',model='metodo',months='mesi',rho='Spearman',mae='errore_medio_posti',hit2='quota_primi_due',first='quota_primo_nei_due',future2='rango_medio_dei_due',pairs='accuratezza_coppie',near='accuratezza_rischio_simile',opp='accuratezza_estremi_opposti',t2='T2',ndcg10='NDCG_10',up2='rialzi_forti_nei_due',down2='ribassi_forti_nei_due',n_pairs='coppie',n_near='coppie_rischio_simile',n_opp='coppie_estremi_opposti',n10='mesi_NDCG',months_near='mesi_rischio_simile',months_opp='mesi_estremi_opposti',low='quota_ultimi_due',mid='quota_centrale',tails='quota_due_estremi',net='saldo_interno')
exp.rename(columns=translate).to_csv(P/'Perseo_ET136_risultati.csv',index=False,decimal=',',float_format='%.9f',sep=';',encoding='utf-8-sig')
v=s.set_index(['market','sample','model'])
c=c.set_index(['market','model'])
bands=read('out/bands.csv').query("block==6 and metric=='rho'").set_index(['market','contrast'])
def get(m,k,ss='main'):return v.loc[m,ss,k]
def n(x):return format(x,'+.4f').replace('.',',').replace('-','−') if abs(x)>=.00005 else '0,0000'
def pos(x):return format(x,'.2f').replace('.',',')
def pct(x):return format(x,'.1%').replace('.',',')
def lab(k):return 'Caso' if k=='random' else k
def tab(h,rows):
    return '<div class="scroll"><table><thead><tr>'+''.join('<th>'+escape(str(i))+'</th>' for i in h)+'</tr></thead><tbody>'+''.join('<tr'+(' class="pick"' if r[0]=='A' else '')+'>'+''.join('<td>'+escape(str(i))+'</td>' for i in r)+'</tr>' for r in rows)+'</tbody></table></div>'
def tails(m):
    # All panels use a 0 to 100% scale.
    z=['<figure><svg viewBox="0 0 640 230" role="img" aria-label="Esiti dei primi due previsti. In verde primi due realizzati, grigio posizioni intermedie e arancione ultimi due." xmlns="http://www.w3.org/2000/svg"><g font-family="system-ui" font-size="16" fill="#193642">']
    for i,(tag,col) in enumerate([('Primi due','#0a7467'),('Posti 3–8','#d8e2e8'),('Ultimi due','#ad4828')]):
        x=72+i*188
        z.append(f'<rect x="{x}" y="7" width="15" height="15" rx="3" fill="{col}"/><text x="{x+25}" y="21">{tag}</text>')
    for i,k in enumerate(['R','I','A','random']):
        t=c.loc[m,k];y=42+i*47;x=70
        z.append(f'<text x="6" y="{y+22}" font-weight="700">{lab(k)}</text>')
        for f,col in zip(['high','mid','low'],['#0a7467','#d8e2e8','#ad4828']):
            w=558*t[f];ink='#193642' if f=='mid' else 'white'
            size=12 if w<55 else 15
            z.append(f'<rect x="{x}" y="{y}" width="{w}" height="34" fill="{col}"/><text x="{x+w/2}" y="{y+22}" text-anchor="middle" fill="{ink}" font-size="{size}">{pct(t[f])}</text>')
            x+=w
    return ''.join(z)+'</g></svg><figcaption>Quote sui due posti previsti. Il caso è la media esatta di tutti gli ordini possibili dei dieci ETF.</figcaption></figure>'
out=['''<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Perseo · ET136 · Chi arriva davanti?</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f2f4f3;color:#193241;font:16px/1.53 system-ui,sans-serif}main{max-width:980px;margin:auto;padding:22px 18px 56px}header{background:#133447;border-radius:16px;color:#fff;padding:clamp(22px,5vw,46px)}h1{font-size:clamp(31px,5.2vw,48px);letter-spacing:-.04em;line-height:1.04;margin:18px 0}header p{font-size:18px;max-width:720px}small{font-size:12px;letter-spacing:.09em;color:#a8e8d9;font-weight:700}h2{font-size:24px;line-height:1.21;letter-spacing:-.02em;margin:36px 0 12px}h3{margin:8px 0}p{max-width:83ch}section,details{padding:16px;margin:12px 0;border-radius:12px;background:white;border:1px solid #d5dfe0}.scroll{overflow-x:auto}table{width:100%;border-collapse:collapse;white-space:nowrap;font-variant-numeric:tabular-nums;font-size:14px}th,td{text-align:right;border-bottom:1px solid #dfe5e6;padding:9px 10px}th:first-child,td:first-child{text-align:left;position:sticky;left:0;background:white;font-weight:650}th,th:first-child,.pick td{background:#def0ec;color:#0b594f}tr:last-child td{border-bottom:0}summary{cursor:pointer;font-weight:bold}aside{background:#fff1d9;padding:16px 21px;border-left:4px solid #c4832c;margin:18px 0}figure{max-width:760px;margin:20px auto}figcaption,.note{font-size:14px;color:#446273}svg{display:block;width:100%;height:auto}a{color:#10665a}label{cursor:pointer;display:inline-block;font-weight:700;margin:3px;padding:8px 13px;border:1px solid #96b5bb;border-radius:7px}input{position:absolute;opacity:0}input:checked+label{background:#153d4c;color:white}input:focus-visible+label{outline:3px solid orange}.panel{display:none}#s0:checked~.p0,#s1:checked~.p1,#s2:checked~.p2{display:block}@media print{body{background:white}main{padding:0}header{background:white;padding:0;color:#163240}small{color:#1a6152}label,input{display:none}.panel{display:block}details>*{display:block}table,figure{break-inside:avoid}td,th{font-size:11px;padding:5px}}
</style><main><header><small>PERSEO &nbsp; / &nbsp; L07 &nbsp; / &nbsp; 18 DICEMBRE 2026</small><h1>Chi arriverà davanti fra gli stessi dieci ETF?</h1><p>Il modello adattivo A migliora la correlazione media rispetto a R, ma resta sotto il semplice riordino I in tutti e tre i panieri. Nessun metodo mostra un vantaggio robusto sul caso nell’ordinare la decina.</p><small>ET136 E ET136B &nbsp; · &nbsp; 99 MESI-PANIERE &nbsp; · &nbsp; ALTRI 14 LAYER CONGELATI</small></header>
<h2>1 &nbsp; Il test sull’ordine futuro</h2><p>Ogni mese R decide quali dieci ETF osservare. Gli otto metodi ricevono esattamente i medesimi nomi. Il rango realizzato dipende dal rendimento tra le aperture di due piani mensili successivi. La correlazione di Spearman vale +1 per una graduatoria perfetta, zero in media per il caso e −1 per l’ordine inverso.</p>''']
out.append(tab(['Paniere','Mesi','R · prodotto','I · ordine ORIG','A · adattivo','A − I'],[[m,int(t.months),n(get(m,'R').rho),n(get(m,'I').rho),n(t.rho),n(t.rho-get(m,'I').rho)] for m in mks for t in [get(m,'A')]]))
out.append('''<aside><strong>Decisione</strong> &nbsp; Mantenere R come riferimento per la composizione e I come confronto per l’ordine interno. A non supera i criteri. Anche I deve ancora dimostrare un vantaggio ripetibile rispetto a un ordine casuale.</aside>
<h2>2 &nbsp; Dove finiscono i due ETF messi in testa?</h2><p>Seleziona un paniere per confrontare i metodi. La quota verde misura quanti dei due migliori futuri compaiono nei due posti previsti. La quota arancione conta quanti dei due previsti scendono al nono o al decimo posto. Ogni mese i due insiemi hanno la stessa dimensione.</p><div class="tabs">''')
for i,name in enumerate(names):
    out.append(f'<input type="radio" name="basket" id="s{i}"'+(' checked' if i==0 else '')+f'><label for="s{i}">{name}</label>')
notes=['R intercetta 20 vincitori interni su 66 posti, ma 17 dei 66 finiscono in coda. A intercetta 11 vincitori e cinque ultimi. Il metodo diretto Q sceglie soprattutto ETF che restano a metà classifica.',
       'R e I intercettano 17 vincitori interni su 68 posti. Dieci scelte di I finiscono fra gli ultimi due, contro dodici per R. Per A i due conteggi sono 13 e 14.',
       'Fra le 64 scelte di A, 17 finiscono ai primi due posti e 16 agli ultimi due. Il modello per coppie P conta 18 e 12. Il vantaggio apparente di P rimane incerto.']
for i,m in enumerate(mks):
    out.append(f'<section class="panel p{i}"><h3>{names[i]} · {int(2*get(m,"R").months)} posti osservati</h3>'+tails(m)+'<p>'+notes[i]+'</p>')
    out.append(tab(['Metodo','Spearman','Errore in posti','Primi due','Ultimi due','Rango medio dei due'],[[lab(k),n(t.rho),pos(t.mae),pct(t.hit2),pct(c.loc[m,k].low),pos(t.future2)] for k in methods+['random'] for t in [get(m,k)]]))
    out.append('<p class="note">Più alto è meglio per Spearman e primi due. Più basso è meglio per errore, ultimi due e rango medio dei due. L’errore è la media degli scarti assoluti sulle dieci posizioni.</p></section>')
out.append('''</div><p><strong>R</strong> combina i ranghi ET90 e ORIG per prodotto. <strong>I</strong> riordina per ORIG i dieci di R. <strong>Q</strong> stima direttamente il rango. <strong>P</strong> impara dai confronti tra ETF con rischio simile. <strong>T</strong> stima l’appartenenza ai primi due. <strong>B</strong> combina la stima Q locale con quelle degli altri due panieri. <strong>U</strong> media i sei ordini a pesi uguali. <strong>A</strong> regola i pesi su errori passati, mantenendo metà del peso complessivo distribuita uniformemente.</p>
<h2>3 &nbsp; Il confronto a rischio simile</h2><p>Quota di coppie ordinate correttamente, calcolata prima nel mese e poi mediata tra i mesi. Sono ammesse coppie con rapporto di volatilità entro 1,05 e probabilità di movimento estremo distante al massimo un punto percentuale. Il caso vale il 50%.</p>''')
out.append(tab(['Paniere','Coppie','R','I','P · coppie','A · adattivo','Estremi opposti'],[[m,int(t.n_near)]+[pct(get(m,k).near) for k in ['R','I','P','A']]+[int(t.n_opp)] for m in mks for t in [get(m,'A')]]))
out.append('''<p>P arriva al 56,4% su Trade Republic, mentre resta sotto il 50% negli altri due panieri. Gli ETF si ripetono nelle coppie dello stesso mese. I pochi casi con un rialzo e un ribasso forte non consentono di concludere che il segno sia prevedibile a rischio simile.</p>
<h2>4 &nbsp; Due definizioni di successo</h2><p>I due migliori della decina possono anche avere rendimenti negativi. Nella metrica storica T2, un rialzo o ribasso forte richiede invece uno scarto di almeno cinque punti percentuali dalla mediana dei rendimenti validi P01 dell’intero paniere.</p>''')
out.append(tab(['Paniere','Primi due reali R → A','Rialzi forti R → A','Ribassi forti R → A','T2 R → A'],[[m,f'{int(round(2*r.months*r.hit2))} → {int(round(2*t.months*t.hit2))}',f'{int(r.up2)} → {int(t.up2)}',f'{int(r.down2)} → {int(t.down2)}',n(r.t2)+' → '+n(t.t2)] for m in mks for r,t in [(get(m,'R'),get(m,'A'))]]))
out.append('''<p>Negli USA A evita nove ribassi forti rispetto a R, ma perde nove vincitori interni. T2 migliora perché penalizza i ribassi. La capacità di trovare i due migliori peggiora. I conteggi sommano occorrenze mensili.</p>
<h2>5 &nbsp; Quanto sono affidabili le differenze?</h2><p>Bande simultanee al 95% della differenza di Spearman, con blocchi di sei mesi. Per dimostrare che l’adattamento aggiunge valore, A deve anche superare la media uniforme U.</p>''')
def interval(m,c0):
    t=bands.loc[m,c0]
    return '['+n(t.lo)+' / '+n(t.hi)+']'
out.append(tab(['Paniere','A − R','A − I','A − U','A − caso'],[[m]+[interval(m,'A-'+k) for k in ['R','I','U','random']] for m in mks]))
out.append('''<p>La differenza media A − U è −0,0096 negli USA, +0,0046 in Europa e circa zero in TR. Nessun confronto con U dimostra un vantaggio robusto. Trasferire informazioni tra mercati migliora la correlazione in TR rispetto a Q, ma lo scarto si inverte togliendo i tre mesi più favorevoli.</p>
<aside><b>ET136B</b> &nbsp; Dopo avere visto il risultato USA, abbiamo controllato entrambe le code per tutti i metodi. Nessuna banda sul saldo tra quota alta e quota bassa esclude zero. Q negli USA seleziona meno spesso ETF che terminano nelle code. La sua quota di vincitori interni è solo il 10,6%.</aside>
<details open><summary>Copertura e limiti</summary><p>174 piani tra gennaio 2022 e ottobre 2026. Quattro piani senza esito utilizzabile e tre decine incomplete. Sono valutabili 167 decine, di cui 99 dal 2024. Un mese per paniere ha lo stesso peso di ogni altro mese di quel paniere. USA in USD, EU e TR in EUR. I dieci nomi sono congelati per ciascuna data.</p>
<p>TR ha 32 mesi utili contro 28 nel confronto principale ET135, che richiedeva dati completi anche in graduatorie esterne. Sui 28 mesi comuni la correlazione di A scende da +0,0314 a +0,0134. Escludendo dalla sola misura le due date europee con chiusura locale successiva alla data di conoscenza di UNICA, A passa da −0,0114 a +0,0045. La disponibilità storica e le rettifiche dei prezzi restano da certificare.</p>
<p>Gli aggiornamenti trimestrali usano soltanto esiti già scaduti prima del trimestre. Lo storico è già stato usato in prove precedenti. ET136 e la diagnosi successiva ET136B usano due famiglie distinte di 90 e 120 confronti, con 12.000 ricampionamenti sincronizzati a blocchi di 3, 6 e 12 mesi per famiglia. Nessuna decisione di portafoglio.</p></details>
<details><summary>Articoli e adattamenti</summary><p>S04 di Poh e altri suggerisce il confronto tra stima puntuale e ordinamento su coppie. S06 di Zhang e altri motiva lo sconto degli errori storici e il confronto con una media semplice. S12 di Poh e altri suggerisce di verificare il trasferimento di informazione nei campioni piccoli. S14 di Borrageiro e altri ispira l’aggiornamento sequenziale del peso degli esperti. Le implementazioni qui usate sono adattamenti lineari per Perseo.</p></details>
<details><summary>Guida al CSV</summary><p>Le quote nel CSV sono frazioni. main è il confronto dal 2024, et135 ne mantiene solo i mesi della prova precedente, common contiene i mesi comuni ai tre panieri e known esclude dalla misura le date con l’anomalia di disponibilità. dev indica il 2022–23 e whole l’intero periodo utilizzabile. Le ultime quattro colonne sono valorizzate per main nella diagnosi ET136B. random è l’attesa esatta per una permutazione uniforme, condizionata alla decina. NDCG_10 usa i mesi informativi del paniere. I conteggi attesi possono essere frazionari.</p></details>
<p class="note">Perseo · L07 · <a href="https://github.com/AM1975MA/Test/commit/11ae304fb1a83eedca80b0e80c47bae66c342213">Protocollo</a> · <a href="https://github.com/AM1975MA/Test/commit/dea868fc8ec6a63866fd3c140f597cb6f3cd2ea6">Misure ET136</a> · <a href="https://github.com/AM1975MA/Test/commit/af25cf1022cb49573310712cc9d9b9c496734c4a">Diagnosi ET136B</a></p></main></html>''')
(P/'Perseo_ET136.html').write_text(''.join(out),encoding='utf8')
