"""Reproducible, offline ET131 report and tidy score file."""
from pathlib import Path
import pandas as pd
from html import escape
R=Path('et131');M=['USA','EU','TR']
def rd(name):
    return pd.read_csv(R/(name+'.csv'))
a=rd('out/summary').set_index(['market','sample','model'])
q=rd('out/support').set_index(['market','sample'])
c=rd('out/intervals').query("block==6").set_index(['market','metric','ref'])
b=rd('b/summary').set_index(['market','sample','model'])
desc={'main':'Criterio principale','tight':'Tolleranza stretta','wide':'Tolleranza ampia','L03both':'Anche con L03 calibrato','reps':'Soli rappresentanti','blind':'Famiglie senza riuso','once':'Una volta per linea¹','common':'Mesi comuni','2024':'2024','2025':'2025','2026':'2026 parziale'}
def n(v,d=2,sign=False):
    if pd.isna(v):return '—'
    return ('+' if sign and v>0 else '')+f'{v:,.{d}f}'.replace(',','@').replace('.',',').replace('@','.').replace('-','−')
def pct(v):return n(v*100)+'%'
def table(head,rows):
    return '<div class="scroll"><table><thead><tr>'+''.join('<th>'+v+'</th>' for v in head)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+str(v)+'</td>' for v in row)+'</tr>' for row in rows)+'</tbody></table></div>'
def csv():
    d=[]
    for m in M:
        for s,name in desc.items():
            w=a.loc[m,s,'P'];z=a.loc[m,s,'N']
            for mod in ['N','P','E','O','V','H','D','noA','neutral','ORIG']:
                if (m,s,mod) not in a.index:continue
                r=a.loc[m,s,mod]
                d.append(dict(test='ET131',unita='coppia',paniere=m,campione=name,modello=mod,mesi=r.months,casi=r.pairs,
                    corretti_pct=r.hit*100,brier=r.brier,delta_su_N_pp=(r.hit-z.hit)*100,pareggi=r.ties))
        for s in ['main','reps']:
            for mod in ['N','P','C','F','neutral']:
                r=b.loc[m,s,mod]
                d.append(dict(test='ET131B',unita='linea-mese',paniere=m,campione=desc[s],modello=mod,mesi=r.months,casi=r.n,
                    corretti_pct=r.hit*100,brier=r.brier,delta_su_N_pp=100*(r.hit-b.loc[m,s,'N'].hit),
                    bilanciata_pct=100*r.balanced,mesi_bilanciata=r.both,positivi_osservati_pct=r.rate*100,probabilita_media_pct=r.prob*100))
    pd.DataFrame(d).to_csv(R/'Perseo_ET131_confronti.csv',index=False,sep=';',decimal=',',float_format='%.9g',encoding='utf-8-sig')
def interval():
    def x(v):return 65+(v+.55)*530
    z=['<svg viewBox="0 0 540 169" role="img" aria-label="Differenza di accuratezza fra P ed N. Tutte le bande comprendono lo zero." xmlns="http://www.w3.org/2000/svg">']
    for i in [-50,-40,-30,-20,-10,0,10,20,30]:
        pos=x(i/100)
        color='#597881' if i==0 else '#e4e9e9'
        z.append(f'<path d="M {pos} 6 v130" stroke="{color}" stroke-width="1"/><text x="{pos}" y="154" text-anchor="middle" fill="#46636b" font-size="12">{n(i,0,True)}</text>')
    for i,m in enumerate(M):
        r=c.loc[m,'hit','N'];y=28+43*i
        color='#007b71' if r['mean']>0 else '#b54829'
        z.append(f'<text x="8" y="{y+5}" font-size="14" fill="#223f4b">{m}</text><path d="M {x(r.lo)} {y} H {x(r.hi)} M {x(r.lo)} {y-5} v10 M {x(r.hi)} {y-5} v10" stroke="{color}" stroke-width="2.5"/><circle cx="{x(r["mean"])}" cy="{y}" r="6" fill="{color}" stroke="white" stroke-width="1.5"/>')
    return ''.join(z)+'</svg>'
def build():
    h="""<!doctype html><html lang="it"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Perseo · ET131 · La direzione a rischio simile</title>
<style>
*{box-sizing:border-box}body{background:#eff3f2;color:#132f3d;margin:0;font:16px/1.53 system-ui,sans-serif;font-variant-numeric:tabular-nums}main{max-width:945px;margin:auto;background:white}header{background:#102e39;color:white;padding:35px 5%}header p{max-width:740px;font-size:17px;margin:12px 0 0;color:#dbecea}h1{font-size:clamp(28px,5vw,43px);line-height:1.13;letter-spacing:-.03em;margin:19px 0 13px}h2{font-size:23px;line-height:1.21;letter-spacing:-.02em;margin:0 0 16px}h3{font-size:17px;margin:20px 0 4px}small{font-size:12px;color:#99dfce;letter-spacing:.14em;text-transform:uppercase;font-weight:650}section,footer{margin:0 5%;padding:28px 0;border-bottom:1px solid #d5e0df}p{margin:8px 0 14px}a{color:#006d65}svg{display:block;width:100%;max-width:660px;margin:10px auto 0}.scroll{overflow-x:auto;margin:12px 0}table{width:100%;white-space:nowrap;border-collapse:collapse;font-size:15px}tr{border-bottom:1px solid #e1e9e9}th,td{text-align:right;padding:10px 11px}th{background:#eef4f3;color:#385663;font-size:13px}td:first-child,th:first-child{text-align:left;font-weight:650}.note,footer{color:#48636a;font-size:14px}.pos,.neg{font-weight:680;color:#007069}.neg{color:#ae3e24}.lead{background:#e5f4f0;border-left:4px solid #008071;padding:16px 19px;margin:18px 0 0}details{border:1px solid #cfdedb;border-radius:6px;margin:12px 0;padding:0 15px}summary{cursor:pointer;font-size:16px;font-weight:680;padding:13px 0}details[open] summary{border-bottom:1px solid #cfdedb}summary::marker{color:#007b71}footer{padding-bottom:32px}.tag{display:block;font-size:11px;text-transform:uppercase;letter-spacing:.12em;color:#007069;font-weight:740;margin-bottom:8px}
@media(max-width:600px){header{padding:24px 5%}section{padding:22px 0}th,td{font-size:13px;padding:8px 7px}small{font-size:10px}details{padding:0 10px}h2{font-size:21px}}@media print{body{background:white}header{background:white;color:#102e39}header p,small{color:#102e39}.scroll{overflow:visible}td,th{font-size:11px;padding:5px}details,svg,table{break-inside:avoid}details::details-content{content-visibility:visible}}
</style></head><body><main>
<header><small>Perseo &nbsp; / &nbsp; ET131 + ET131B &nbsp; / &nbsp; 18 dicembre 2026</small><h1>Quale ETF finirà nella coda positiva?</h1><p>A rischio simile, il nuovo modello distingue meglio i segni opposti in Trade Republic. Negli Stati Uniti cambia poco. In Europa perde precisione. Gli altri 14 layer restano invariati.</p></header>
<section><span class="tag">01 · Confronto principale</span><h2>Due ETF simili, due esiti opposti</h2>
<p>Per ciascun mese e paniere abbiamo abbinato ETF di famiglie diverse prima di conoscere i rendimenti dall’apertura del primo piano mensile a quella del mese seguente. La volatilità maggiore può superare la minore al massimo del 5%. La probabilità di estremo può differire al massimo di un punto percentuale.</p>
<p>La verifica considera i casi in cui un ETF supera la mediana dei rappresentanti di almeno cinque punti percentuali e l’altro le resta sotto di almeno cinque. Vince il modello che assegna più probabilità di rialzo al primo. Il 50% indica un ordine casuale.</p>"""
    rows=[]
    for m in M:
        r=a.loc[m,'main','P'];s=a.loc[m,'main','N'];d=r.hit-s.hit
        rows.append([m,int(r.months),n(r.pairs,0),pct(s.hit),pct(a.loc[m,'main','E'].hit),'<strong>'+pct(r.hit)+'</strong>',f'<span class="{"pos" if d>0 else "neg"}">{n(100*d,2,True)}</span>'])
    h+=table(['Area','Mesi','Coppie','N','ET130','P','Δ su N'],rows)
    h+="""<p class="note">N è il riferimento di ET122. La colonna ET130 mostra la variante di segno studiata nell’ultimo ciclo. P è la nuova regressione addestrata sulle differenze fra coppie. Δ indica la variazione in punti percentuali. Ogni mese informativo pesa allo stesso modo. Il numero di coppie non equivale al numero di osservazioni indipendenti.</p>
<div class="lead"><strong>Il limite decisivo</strong><br>Il 57,63% di TR riguarda il confronto fra due ETF che finiranno in code opposte. Al momento della previsione questa condizione è ignota. In TR le coppie con segni estremi opposti sono 10.302 su 2.227.530 coppie con entrambi gli esiti osservabili, circa lo 0,46%.</div></section>
<section><span class="tag">02 · Solidità</span><h2>Quanto è preciso il vantaggio su N?</h2>"""
    h+=interval()
    h+="""<p class="note">Punti percentuali di accuratezza guadagnati o persi. Il punto indica la stima e la linea la banda simultanea al 95% con blocchi di sei mesi. Le tre bande attraversano zero. Con soli 17 mesi informativi, l’Europa ha valore descrittivo.</p>"""
    h+=table(['Area','Vantaggio','Banda 95%','Senza i 3 mesi migliori'],[[m,n(100*r['mean'],2,True),n(100*r.lo,2,True)+' / '+n(100*r.hi,2,True),n(100*r.omit3,2,True)] for m in M for r in [c.loc[m,'hit','N']]])
    h+="""<p>In TR la sola volatilità ordina correttamente il 51,59% delle coppie. Ridurre la sicurezza di N lascia l’ordine al 51,34%. Usando le sei variabili direzionali senza N si arriva al 57,43%, vicino al 57,63% del modello completo. Il guadagno osservato si concentra quindi nella componente che confronta la direzione dei due ETF.</p><p>In TR una linea compare fino a 53 volte nello stesso mese. Limitando ogni famiglia a una coppia scelta prima dell’esito, P ottiene <b>57,14%</b> e N il 50,37% su 200 coppie in 30 mesi. Fra i soli rappresentanti P arriva al 56,97%, molto vicino al 56,59% della graduatoria ORIG.</p>
<p>In TR il vantaggio su N cambia nel 2026. Nei primi nove mesi valutabili P scende al 54,42% contro il 61,72% di N. È il motivo principale per richiedere mesi nuovi prima di usare questa previsione.</p><p>Apri un paniere per leggere i dati per anno, la sensibilità alle tolleranze e il confronto tra modelli.</p>"""
    for m in ['TR','USA','EU']:
        h+=f'<details><summary>{m} · '+{'USA':'Stati Uniti','EU':'Europa','TR':'Trade Republic'}[m]+'</summary>'
        h+=table(['Campione','Mesi','Coppie','N','P','P − N (pp)'],[[name,int(r.months),n(r.pairs,0),pct(a.loc[m,k,'N'].hit),pct(r.hit),n(100*(r.hit-a.loc[m,k,'N'].hit),2,True)] for k,name in desc.items() for r in [a.loc[m,k,'P']]])
        h+='<p class="note">Tolleranza stretta del 2% e 0,5 punti. Ampia del 10% e 2 punti. L03 calibrato aggiunge un controllo sulla stima già archiviata. ¹ La selezione di una sola coppia per linea fra le coppie già discordanti usa l’esito e serve solo come diagnosi. I mesi comuni sono 14.</p>'
        h+=table(['Modello','Ordine corretto','Brier di coppia'],[[name,pct(r.hit),n(r.brier,5)] for k,name in [('P','P · Coppie'),('N','N · ET122'),('E','L04 di ET130'),('O','ET90'),('V','Solo volatilità'),('noA','N senza persistenza e accelerazione'),('H','Metà logit di N'),('D','Coppie senza N'),('neutral','Neutro')] for r in [a.loc[m,'main',k]]])
        h+='<p class="note">Un Brier più basso indica minore errore delle probabilità. Ridurre la sicurezza di N senza cambiare l’ordine lascia invariata la percentuale di confronti corretti.</p></details>'
    h+="""</section><section><span class="tag">03 · Controllo aggiuntivo ET131B</span><h2>Che cosa sappiamo sul singolo ETF?</h2>
<p>Qui entra ogni estremo con almeno un altro ETF di rischio simile individuato prima dell’esito, anche se il secondo non si muove molto. Ogni linea conta una volta al mese. Il controllo è stato progettato dopo la lettura del confronto fra coppie.</p>
<p>Abbiamo aggiunto a P una correzione comune per trimestre e paniere, calcolata sui soli esiti maturi. Questa versione C conserva tutti gli ordini di coppia e cerca di migliorare la probabilità individuale. F usa soltanto la frequenza storica dei segni positivi.</p><h3>Errore di Brier sul singolo ETF · più basso è meglio</h3>"""
    h+=table(['Area','Estremi','N','P','C','F','Neutro'],[[m,n(b.loc[m,'main','N'].n,0)]+[n(b.loc[m,'main',k].brier,5) for k in ['N','P','C','F','neutral']] for m in M])
    h+="""<p>C migliora rispetto al 50% in USA e TR a tutte le lunghezze di blocco. In nessun mercato dimostra un vantaggio simultaneo su N o sulla sola frequenza storica. In Europa il 50% ha l’errore minore fra i cinque confronti.</p>
<h3>Se rialzi e ribassi pesano uguale</h3><p>Tra gli estremi, la quota di scarti positivi supera il 60% in USA e TR. Un modello che dice sempre “positivo” può perciò apparire accurato. La misura bilanciata dà metà peso a ciascun segno nei mesi in cui sono presenti entrambi.</p>"""
    h+=table(['Area','Mesi','N','P','C','F'],[[m,int(b.loc[m,'main','N'].both)]+[pct(b.loc[m,'main',k].balanced) for k in ['N','P','C','F']] for m in M])
    h+="""<p>In TR, tra gli estremi appaiabili, l’accuratezza ordinaria è quasi identica per N e P. Dando lo stesso peso ai due segni, P guadagna 3,43 punti su N. In USA la correzione C assegna segno positivo nel 90,40% dei casi medi mensili e l’accuratezza bilanciata scende al 48,34%.</p><h3>Quota corretta senza riequilibrare i segni</h3>"""
    h+=table(['Area','Mesi','Positivi reali','N','P','C','F'],[[m,int(b.loc[m,'main','N'].months),pct(b.loc[m,'main','N'].rate)]+[pct(b.loc[m,'main',k].hit) for k in ['N','P','C','F']] for m in M])
    h+="""<div class="lead"><strong>Decisione di ricerca</strong><br>Conservare P per una verifica specifica in TR su nuovi mesi. In USA la maggiore precisione delle probabilità di coppia convive con una peggiore probabilità individuale prima della correzione. In EU mantenere N come riferimento. Nessuna sostituzione comune del layer 04.</div></section>
<footer><b>Metodo e limiti</b><p>Gennaio 2022 – dicembre 2023 per lo sviluppo iniziale. Verifica interna da gennaio 2024 all’ultima scadenza osservabile, su mesi già studiati. I piani arrivano a ottobre 2026. Esiti fino a settembre in USA e TR e a ottobre in EU. La direzione riguarda lo scarto dalla mediana dei rappresentanti, che può avere un segno diverso dal rendimento dell’ETF. Il modello ET90 di estremo dipende dalla volatilità relativa a 63 sedute. Le due tolleranze sono collegate.</p><p>P confronta l’andamento relativo in tre finestre, persistenza, accelerazione e differenza tra movimenti durante la seduta e fra chiusura e apertura. Ogni trimestre apprende sui soli confronti passati con esito concluso. Le bande usano 12.000 ricampionamenti congiunti del calendario a blocchi di 3, 6 e 12 mesi. Correzione per 12 confronti in ciascuna prova. Nessun aggiornamento di UNICA, nessuna simulazione di conto. Prezzi e ammissioni storiche non certificati.</p>
<a href="https://github.com/AM1975MA/Test/blob/146ad79b55ca933f5a88427861d1882d3f676907/docs/perseo/esperimenti/2026-12-18_ET131_v1.md">Protocollo ET131</a> · <a href="https://github.com/AM1975MA/Test/blob/b71a7b512aaa2a7ed1ed0d28fce65ceaae382515/docs/perseo/esperimenti/2026-12-18_ET131B_v1.md">Protocollo ET131B</a></footer></main></body></html>"""
    (R/'Perseo_ET131.html').write_text(h)
if __name__=='__main__':csv();build()
