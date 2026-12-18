"""Offline report. Execute from research/perseo_20261124/et."""
import pandas as pd,numpy as np
from pathlib import Path
D=Path('et132')
def rd(p):return pd.read_csv(D/p,float_precision='round_trip')
a=rd('out/summary.csv')
b=rd('b/summary.csv')
c=rd('c/bands.csv')
u=rd('c/contributions.csv')
markets=['USA','EU','TR']
names={'ORIG':'Ordine iniziale','VOL':'Volatilità relativa','ET90':'Probabilità di rialzo','L07':'Scelta trimestrale','P':'Coppie','S':'Lista','M':'Media dei due modelli','R':'Prodotto dei ranghi'}
s=b.set_index(['market','sample','model'])
def r(m,k,t='main'):return s.loc[(m,t,k),:]
def f(x,n=4,sign=False):
    if pd.isna(x):return '—'
    return ('+' if sign and x>0 else '')+f'{x:.{n}f}'.replace('.',',').replace('-','−')
def d(x):return f(x,4,True)
def pct(x):return f(100*x,2)+'%'
def counts(t,i):return str(int(t['up'+str(i)]))+' / '+str(int(t['down'+str(i)]))
def tbl(h,rows):
    return '<div class="scroll"><table><thead><tr>'+''.join('<th>'+v+'</th>' for v in h)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+str(v)+'</td>' for v in row)+'</tr>' for row in rows)+'</tbody></table></div>'
def bandchart():
    x=lambda v:85+(v+.1)*1460
    z=['<svg viewBox="0 0 510 155" role="img" aria-label="Vantaggio di R su L07 e bande simultanee. Tutte le bande attraversano zero." xmlns="http://www.w3.org/2000/svg">']
    for i in [-.10,-.05,0,.05,.10,.15]:
        col='#46626e' if i==0 else '#d3dedd'
        z.append(f'<path d="M{x(i)} 5v112" stroke="{col}"/><text x="{x(i)}" y="139" fill="#46626e" text-anchor="middle" font-size="12">{f(i,2,True)}</text>')
    for i,m in enumerate(markets):
        g=c.query("market==@m and model=='R' and ref=='L07' and block==6").iloc[0];y=i*39+22
        z.append(f'<text x="0" y="{y+4}" fill="#173745" font-size="14">{m}</text><path d="M{x(g.lo)} {y}H{x(g.hi)}M{x(g.lo)} {y-5}v10M{x(g.hi)} {y-5}v10" stroke="#04766a" stroke-width="2.4"/><circle cx="{x(g.delta)}" cy="{y}" r="5.5" fill="#04766a" stroke="white" stroke-width="1.5"/>')
    return ''.join(z)+'</svg>'
def export():
    assert len(b)==232 and len(c)==252
    for m in markets:
        for k in ['L07','ET90','ORIG','VOL']:
            x=a.query("market==@m and model==@k and sample=='main'").iloc[0]
            assert x.months==r(m,k).months and abs(x.ndcg-r(m,k).ndcg)<1.e-12
    pd.concat([a.assign(test='ET132'),b.assign(test='ET133')],ignore_index=True).rename(columns={
        'market':'paniere','model':'metodo','sample':'campione','months':'mesi','ndcg':'NDCG_10','ap':'AP','auc':'AUC',
        'pairs':'coppie','pair_months':'mesi_coppie','pair':'accuratezza_coppie','miss':'posti_mancanti','same_order':'mesi_ordine_ET90',
        'same10':'mesi_stessi_10_ET90','same_head':'mesi_stesso_ordine_10_ET90',**{q+str(i):t+str(i) for q,t in zip(['up','down','net'],['rialzi_','ribassi_','saldo_quota_']) for i in (2,5,10)}
    }).to_csv(D/'Perseo_ET132_133_classifiche.csv',index=False,sep=';',decimal=',',float_format='%.10g',encoding='utf-8-sig')
def build():
    h="""<!doctype html><html lang="it"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Perseo · La qualità dei primi dieci</title><style>
*{box-sizing:border-box}body{margin:0;color:#153542;background:#eff3f2;font:16px/1.53 system-ui,sans-serif;font-variant-numeric:tabular-nums}main{max-width:970px;background:white;margin:auto}header{background:#102e39;color:#fff;padding:36px 5%}header small{letter-spacing:.13em;color:#9be5d2;font-weight:700}h1{font-size:clamp(28px,5vw,43px);margin:14px 0;letter-spacing:-.03em;line-height:1.13}header p{margin:0;color:#d4e5e9;font-size:17px}a{color:#05695e;text-underline-offset:3px}section,footer{margin:0 5%;padding:26px 0;border-bottom:1px solid #d5e0e0}.lead{border-left:4px solid #108b79;background:#e9f8f3;padding:16px}.tag{color:#077267;font-weight:700;font-size:13px;text-transform:uppercase;letter-spacing:.09em}h2{font-size:23px;line-height:1.25;margin:6px 0 17px;letter-spacing:-.01em}h3{font-size:17px;margin-bottom:6px}.note,footer{font-size:14px;color:#49616a}.scroll{overflow-x:auto;margin:14px 0}table{width:100%;border-collapse:collapse;font-size:14px;white-space:nowrap}th,td{text-align:right;vertical-align:top;padding:10px 9px;border-bottom:1px solid #cddedd}th{color:#f5fcfc;background:#184652}tr:nth-child(even){background:#f2f7f6}td:first-child,th:first-child{text-align:left;font-weight:600}td strong{color:#027565}summary{cursor:pointer;padding:14px 0;font-weight:700}details{border:1px solid #c9dcd8;border-radius:6px;padding:0 14px;margin:9px auto}svg{display:block;max-width:640px;width:100%;margin:auto}
@media(max-width:620px){header{padding:25px 5%}body{font-size:15px}h2{font-size:21px}table{font-size:13px}th,td{padding:8px 7px}small{font-size:11px}details{padding:0 9px}}@media print{body{font-size:10pt}header,th{background:white;color:#123}header p,header small{color:#194455}tr,h2,svg,table{break-inside:avoid}h2,h3{break-after:avoid}.scroll{overflow:visible}table{font-size:9pt}details::details-content{content-visibility:visible}}
</style></head><body><main><header><small>PERSEO · L07 &nbsp; / &nbsp; 18 DICEMBRE 2026</small><h1>Quale graduatoria porta i rialzi in testa?</h1><p>Il prodotto dei ranghi ottiene il punteggio medio più alto nei tre panieri. In Europa, però, il guadagno si concentra dal terzo al decimo posto. La prima coppia merita una verifica separata.</p></header>
<section><span class="tag">ET132 · Riferimenti congelati</span><h2>Da dove partiamo</h2><p>Misuriamo quanto in alto compaiono gli ETF che nel mese guadagneranno almeno cinque punti percentuali in più della mediana dei rappresentanti. Il ribasso forte è definito in modo simmetrico. Sono risultati relativi, da apertura ad apertura.</p>
<p>La <b>NDCG@10</b> dà più peso a un rialzo al primo posto che al decimo. Vale 1 se tutti i rialzi che possono stare nei dieci occupano le posizioni migliori possibili. Ogni mese pesa uguale. Il valore non è una percentuale di successo.</p>"""
    h+=tbl(['Paniere','Mesi','ORIG','VOL','ET90','L07'],[[m,int(r(m,'R').months)]+[f(r(m,k).ndcg) for k in list(names)[:4]] for m in markets])
    h+="""<p class="note">ORIG è la graduatoria iniziale. VOL ordina per volatilità relativa a 63 sedute. ET90 ordina per probabilità di forte rialzo. L07 è la scelta trimestrale archiviata in ET130. In TR coincide con ET90 in tutti i 28 mesi principali. I numeri di questa tabella sono rimasti identici nel confronto a otto metodi.</p></section>
<section><span class="tag">ET133 · Ottimizzazione</span><h2>Stessi venti candidati, quattro modi di ordinarli</h2><p>P confronta coppie di ETF. S impara dalla lista mensile. Il candidato principale M combina per metà ciascuno dei due punteggi. R è il controllo semplice. In tutti i casi, dall’ETF in posizione 21 in poi resta l’ordine ET90.</p>"""
    h+=tbl(['Paniere','P · Coppie','S · Lista','M · Media','R · Prodotto'],[[m]+[f(r(m,k).ndcg) for k in ['P','S','M']]+['<strong>'+f(r(m,'R').ndcg)+'</strong>'] for m in markets])
    h+="""<p class="lead"><b>Come funziona R</b><br>Fra i venti ETF con probabilità ET90 più alta, moltiplica la posizione ET90 per la posizione ORIG dell’ETF nell’intero universo idoneo. Ordina il prodotto dal più piccolo al più grande. Per esempio, un ETF terzo e quarto nelle due graduatorie ottiene 12 e precede un ETF primo e ventesimo, che ottiene 20. A parità prevale il rango ET90.</p>
<p>M migliora su L07 negli USA e in TR ma peggiora in Europa. R supera M in tutti e tre i panieri sul campione principale. La verifica di R è successiva alla lettura del risultato. Nessun aggiornamento della strategia.</p></section>
<section><span class="tag">Effetti sulle posizioni</span><h2>Rialzi e ribassi nei primi posti</h2><p>Ogni coppia di numeri riporta <b>rialzi / ribassi</b> forti. Gli stessi ETF possono ricomparire in mesi diversi. I primi due posti descrivono la graduatoria, indipendentemente dai titolari del piano.</p>"""
    h+=tbl(['Paniere','Posti','L07','ET90','M','R'],[[m,'1–'+str(i)]+[counts(r(m,k),i) for k in ['L07','ET90','M','R']] for m in markets for i in (2,5,10)])
    h+="""<p><b>USA.</b> Rispetto a ET90, R mantiene 96 rialzi nei dieci e ne porta tre in più nelle prime due posizioni. Con ORIG i ribassi nei primi due sono soltanto 10 contro i 18 di R.</p><p><b>EU.</b> Rispetto a L07, R conserva 13 rialzi nei primi due ma diminuisce il loro contributo al punteggio normalizzato. Nei dieci aggiunge sei rialzi e quattro ribassi.</p><p><b>TR.</b> Rispetto a L07, R guadagna 14 rialzi e riduce di tre i ribassi nei dieci. Rispetto a ORIG aggiunge anche 54 ribassi nei dieci. Il riferimento scelto cambia l’interpretazione del risultato.</p></section>
<section><span class="tag">ET133B · Verifica esplorativa</span><h2>Quanto è stabile il vantaggio di R su L07?</h2>"""
    h+=bandchart()
    g=c.query("model=='R' and ref=='L07' and block==6").set_index('market')
    h+=tbl(['Paniere','Δ NDCG','Banda 95%','Senza i 3 mesi migliori'],[[m,d(g.loc[m].delta),d(g.loc[m].lo)+' / '+d(g.loc[m].hi),d(g.loc[m].omit3)] for m in markets])
    h+="""<p class="note">Ogni intervallo a sei mesi attraversa lo zero. Le bande correggono insieme 84 confronti, con 12.000 ricampionamenti sincronizzati del calendario. Su blocchi da tre e sei mesi nessun confronto esclude zero. Con blocchi da dodici succede in otto casi. Il requisito di stabilità a tutte le lunghezze non è soddisfatto.</p><h3>Da quali posizioni arriva la differenza?</h3>"""
    t=u[u.ref=='L07'].set_index('market')
    h+=tbl(['Paniere','Posti 1–2','Posti 3–10','Totale R − L07'],[[m]+[d(t.loc[m,k]) for k in ['first2','rest','delta']] for m in markets])
    h+="""<p>I due contributi usano lo stesso massimo mensile ideale. In Europa il saldo positivo dipende dai posti 3–10. In TR, togliendo il 2026, il vantaggio totale scende a +0,0042.</p></section><section><span class="tag">Controlli</span><h2>Risultati per paniere</h2><p>Apri il paniere per confrontare gli otto metodi e i diversi periodi.</p>"""
    for m in markets:
        h+='<details><summary>'+m+' · '+dict(USA='Stati Uniti',EU='Europa',TR='Trade Republic')[m]+'</summary>'
        h+=tbl(['Metodo','NDCG@10','AP','AUC','Coppie corrette'],[[k+' · '+names[k],f(v.ndcg),f(v.ap),f(v.auc),pct(v.pair)] for k in names for v in [r(m,k)]])
        v=r(m,'R')
        h+=f'<p class="note">AP misura la precisione media lungo la graduatoria. AUC misura quanto spesso un rialzo viene prima di un altro esito. L’ultima colonna considera {int(v.pairs)} coppie con estremi opposti di famiglie diverse in {int(v.pair_months)} mesi, a volatilità entro il 5% e probabilità di estremo entro un punto. Ogni mese informativo ha peso uguale.</p>'
        h+=tbl(['Periodo','Mesi','L07','ET90','M','R'],[[label,int(r(m,'R',code).months)]+[f(r(m,k,code).ndcg) for k in ['L07','ET90','M','R']] for code,label in [('dev','2022–23'),('2024','2024'),('2025','2025'),('2026','2026 parziale'),('common','Mesi comuni'),('sensitivity','Con posti mancanti'),('whole','Intero periodo')]])
        h+='<p class="note">Nella sensibilità ogni posto senza esito resta vuoto e dà contributo nullo. La serie comune usa 25 mesi condivisi dai tre panieri.</p></details>'
    h+="""</section><footer><b>Metodo e riproducibilità</b><p>Primo piano del mese, storico 2022–26 già studiato. Verifica interna da gennaio 2024 fino a settembre 2026 per USA e TR e a ottobre per EU. Esclusi dal confronto principale un mese USA e quattro EU senza rialzi e cinque TR con almeno un esito mancante nei dieci. In EU due chiusure locali precedono l’apertura ma seguono la data informativa di UNICA. Escludendo i relativi piani dalla misura, R ottiene 0,3469 contro 0,3318 di L07 su 28 mesi.</p>
<p>Stime trimestrali separate per mercato sui soli esiti maturi. Sei caratteristiche tecniche di ET131 e rango ORIG. I due modelli addestrati usano una penalità fissa. Il controllo R non ha coefficienti stimati. L’ottimizzazione riguarda soltanto L07. L01–06 e L08–15 invariati. Storico di ammissioni, rettifiche e rendimenti totali da certificare. Nessun rendimento di portafoglio calcolato.</p><p><b>Rettifica verificata.</b> Il calcolo del prodotto intero evita arrotondamenti nei pari merito. Cambiano 23 posizioni in 11 piani. Dal 2024 i componenti dei primi 2, 5 e 10 rimangono identici. La NDCG@10 di R in Europa passa da 0,3298 a 0,3306. Sugli altri due panieri la media principale rimane identica.</p><p>S04, <a href="https://scispace.com/papers/building-cross-sectional-systematic-strategies-by-learning-46lmy28g7i?utm_source=chatgpt&utm_medium=tool">Poh e colleghi</a>, suggerisce il confronto fra coppie e liste. S01, <a href="https://scispace.com/papers/on-the-predictability-of-etf-returns-with-technical-6313gsn6gg07?utm_source=chatgpt&utm_medium=tool">Gong e Müller</a>, motiva le variabili tecniche. Il test adatta questi spunti ai rappresentanti di Perseo.</p>
<p><a href="https://github.com/AM1975MA/Test/commit/d044f325b10671d168769aa3cc9f496ebd7d2e74">Protocollo ET132</a> · <a href="https://github.com/AM1975MA/Test/commit/1fdad970e080c18bbf36a9d4d5fc39a20ce08fef">Protocollo ET133</a> · <a href="https://github.com/AM1975MA/Test/commit/c68ba2bc9a5fb365d9ab6a9c6cb6acc5a7468933">Protocollo ET133B</a> · <a href="https://github.com/AM1975MA/Test/tree/41deacd15db5a07dccb81806320f8bbf6d90c4c7/research/perseo_20261124/et/et132">Tabelle e codice di misura</a></p></footer></main></body></html>"""
    (D/'Perseo_ET132_133.html').write_text(h)
if __name__=='__main__':export();build()
