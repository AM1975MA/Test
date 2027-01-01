from pathlib import Path
import pandas as pd
import html
import numpy as np
from itertools import product
from metrics import hs,models,areas,targets
def dec(x,n=3,sign=False):
    return (format(float(x),('+' if sign else '')+'.'+str(n)+'f')).replace('.',',').replace('-','−')
def pct(x):
    return dec(x*100,2)+'%'
def html_report():
    d=pd.read_csv('out/misure.csv')
    b=pd.read_csv('out/intervalli.csv')
    extra=pd.read_csv('out/secondarie.csv')
    result=pd.read_csv('out/decisioni.csv')
    n=int(result.promuovere.sum())
    article=Path('sintesi.txt').read_text().splitlines()
    out=['''<!DOCTYPE html><html lang="it"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Perseo ETF • Kronos e FinText</title>
<style>
*{box-sizing:border-box}body{font:16px/1.53 system-ui,sans-serif;margin:0;background:#f6f7f5;color:#182f3c}
main{max-width:1070px;margin:auto;padding:36px 22px 65px}
header{background:#102e41;color:#fff;padding:36px 0 42px;border-top:5px solid #50d7bb}
header>div{max-width:1070px;margin:auto;padding:0 22px}
header p{color:#d9ebe9;margin:6px 0 0}
h1,h2,h3{line-height:1.16;letter-spacing:-.03em}
h1{font-size:clamp(29px,5vw,47px);max-width:850px;margin:16px 0 12px}
h2{font-size:25px;margin-top:1.5em}h3{font-size:19px}
small,.small{font-size:13px;color:#466370}
label{font-size:13px;font-weight:650}select{font:inherit;display:block;margin-top:6px;background:white;border:1px solid #aebebe;padding:9px 10px;border-radius:4px;color:#17364a}
nav{display:flex;flex-wrap:wrap;gap:12px 24px;margin:16px 0;padding:16px 0;border-top:1px solid #b9cdcb}
p{max-width:870px}a{color:#07675c;text-underline-offset:3px}
.tag{color:#71e6cb;text-transform:uppercase;font-size:12px;letter-spacing:.13em;font-weight:700}
.summary{background:#e2f1eb;border-left:4px solid #128974;padding:12px 20px;margin-top:0}
.scroll{overflow:auto;background:white;border:1px solid #dae2e0}
table{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums;font-size:14px;white-space:nowrap}
th,td{text-align:right;padding:10px 12px;border-bottom:1px solid #e6eceb}
th{background:#e7eeed;font-size:13px}th:first-child,td:first-child{text-align:left;position:sticky;left:0;background:#edf3f2;font-weight:600}
tr.k td{background:#e3f2ec}tr.k td:first-child{color:#085d52;background:#d3eee3}
td span{display:inline-block;width:64px;background:#d6e5e3;vertical-align:middle;border-radius:2px;height:7px;margin-left:9px;text-align:left;overflow:hidden}
td i{display:block;height:100%;background:#286d80}
section[hidden]{display:none}footer{margin-top:32px;border-top:1px solid #afbfbc;padding-top:10px}
@media(max-width:600px){main{padding:18px 12px}header>div{padding:0 16px}th,td{font-size:12px;padding:8px}td span{display:none}nav{gap:10px 12px}select{max-width:93vw}h2{font-size:22px}}
@media print{body{background:white}header{color:#102e41;background:white;padding:8px 0}.tag,header p{color:#20404a}nav{display:none}.scroll{border:0;overflow:visible}table{font-size:10px}th,td{padding:5px}main{padding:0}section{break-inside:avoid}td span{display:none}}
</style></head><body><header><div><div class="tag">Perseo ETF &nbsp; / &nbsp; Ricerca KR &nbsp; / &nbsp; 1 gennaio 2027</div><h1>Kronos e FinText sui tre universi ETF</h1><p>7.074 coppie data–ETF · 27.709 esiti per modello · 4 orizzonti</p></div></header><main>''']
    out.append('<div class="summary"><strong>'+html.escape(article[0])+'</strong><p>'+html.escape(article[1])+'</p></div>')
    for line in article[2:]:out.append('<p>'+html.escape(line)+'</p>')
    out.append(f'<p><b>{n} su 48</b> combinazioni di modello, orizzonte e funzione superano il criterio comune alle tre aree. Le prove sono retrospettive. Non simulano ordini o costi.</p>')
    out.append('''<h2>Confronto a parità di ETF</h2><p>La prima tabella misura la direzione e la capacità di ordinare i titoli. La seconda misura il rischio e la stabilità del punteggio. Il verde identifica Kronos. I decimali sono arrotondati.</p>
<nav><label>Universo<select id="market"><option value="all">Tutti</option><option>TR</option><option>USA</option><option>EU</option></select></label><label>Orizzonte<select id="horizon"><option value="all">Tutti</option><option value="1">1 seduta</option><option value="2">2 sedute</option><option value="5">5 sedute</option><option value="21">21 sedute</option></select></label><label>Finestra<select id="period"><option value="intero">Dal 3 giugno 2024</option><option value="pubblicati">Dal 14 novembre 2025</option></select></label></nav>
<p class="small">Il segno è l’accuratezza bilanciata, con riferimento al 50%. L’IC è la correlazione di rango media per data, da −1 a +1. Δ mix misura la variazione di IC combinando in parti uguali i ranghi del modello e della continuità X6. Un valore positivo indica un miglioramento. Per il rischio si usa il modulo del rendimento futuro, confrontato con la volatilità storica a 21 sedute. La stabilità misura quanto concordano le classifiche ottenute dividendo gli otto percorsi in due gruppi.</p>''')
    def table(headers,vals):
        out.append('<div class="scroll"><table><thead><tr>'+''.join('<th>'+v+'</th>' for v in headers)+'</tr></thead><tbody>')
        for v in vals:out.append('<tr'+(' class="k"' if v[0].startswith('Kronos') else '')+'>'+''.join('<td>'+str(s)+'</td>' for s in v)+'</tr>')
        out.append('</tbody></table></div>')
    for period,m,h in product(['intero','pubblicati'],areas,hs):
        part=d[(d.area==m)&(d.H==h)&(d.periodo==period)]
        row=part.iloc[0];text='1 seduta' if h==1 else f'{h} sedute'
        out.append(f'<section data-m="{m}" data-h="{h}" data-p="{period}"'+(' hidden' if period!='intero' else '')+f'><h3>{m} · {text}</h3><p class="small">{int(row.date)} date · {int(row.n)} esiti · Continuità X6 con IC {dec(row.IC_cont)} · Momentum annuo con IC {dec(row.IC_anno)}</p>')
        a=[];c=[]
        for _,r in part.iterrows():
            label={'Kronos':'Kronos-mini','Chronos':'Chronos Tiny','TimesFM':'TimesFM 8M'}[r.modello]
            a.append([label,pct(r.balanced),dec(r.IC),dec(r.IC_mix),dec(r.aggiunta,3,True),dec(r.MAE_pb,1)])
            c.append([label,dec(r.IC_amp),dec(r.IC_vol),dec(r.rischio,3,True),dec(r.split) if np.isfinite(r.split) else 'Deterministico'])
        table(['Modello','Segno','IC','IC mix','Δ mix','Errore medio¹'],a)
        out.append('<div style="height:10px"></div>')
        table(['Modello','IC ampiezza','IC vol. 21','Δ rischio','Stabilità'],c)
        out.append('<p class="small">¹ Errore assoluto medio in punti base. Con rendimento previsto nullo sarebbe '+dec(row.MAE_zero_pb,1)+' punti base.</p>')
        if period=='intero':
            u=b[(b.area==m)&(b.H==h)&(b.modello=='Kronos')]
            vals=[]
            for x,lab in zip(targets,['Segno − 50%','IC','Δ mix','Δ rischio']):
                g=u[u.metrica==x].sort_values('blocco')
                def fmt(v):return dec(v*100,2,True)+' pp' if x=='segno' else dec(v,3,True)
                vals.append([lab,fmt(g.effetto.iloc[0])]+[fmt(v.limite_inf)+' … '+fmt(v.limite_sup) for _,v in g.iterrows()])
            out.append('<details><summary>Intervalli simultanei al 95% per Kronos</summary>');table(['Misura','Stima','Blocco di 5 date','Blocco di 10 date'],vals);out.append('</details>')
        out.append('</section>')
    out.append('''<footer><h2>Come leggere la prova</h2>
<p>Ogni cinque sedute locali, dal 3 giugno 2024, si considerano fino a venti ETF dell’universo X6 con maggiore controvalore medio e almeno 64 barre valide. L’ultima apertura disponibile è del 2 novembre 2026. Si entra all’apertura successiva al segnale e si misura fino all’apertura successiva a 1, 2, 5 o 21 sedute. Una data manca se un esito è incompleto. I calendari sono distinti.</p>
<p>Kronos-mini usa aperture simulate. Chronos Tiny e TimesFM 8M di FinText usano rendimenti da chiusura a chiusura come approssimazione. I due modelli sono addestrati su rendimenti in eccesso e qui ricevono rendimenti senza sottrarre il tasso privo di rischio. I canali dei quantili di TimesFM non sono stati usati. Per i modelli stocastici si usano otto percorsi.</p>
<p>Ogni area ha 48 confronti corretti con il massimo standardizzato su 4.999 ricampionamenti a blocchi. Una funzione supera il criterio solo con entrambi i limiti inferiori sopra zero in tutte le aree e segno positivo sul sottoinsieme successivo alla pubblicazione dei pesi. Lo storico e i cataloghi sono già stati esaminati. Il numero di date indipendenti è inferiore al numero di esiti.</p>
<p><a href="https://github.com/shiyu-coder/Kronos/issues/117">Taglio temporale Kronos</a> · <a href="https://huggingface.co/FinText/Chronos_Tiny_2023_Global">FinText Chronos</a> · <a href="https://huggingface.co/FinText/TimesFM_8M_2023_Global">FinText TimesFM</a></p></footer></main>
<script>const pick=id=>document.getElementById(id).value;const filter=()=>{for(const s of document.querySelectorAll('section')){s.hidden=!(s.dataset.p===pick('period') && ['all',s.dataset.m].includes(pick('market')) && ['all',s.dataset.h].includes(pick('horizon')))}};document.querySelectorAll('select').forEach(e=>e.addEventListener('change',filter));filter();</script></body></html>''')
    Path('Perseo_Kronos.html').write_text(''.join(out))
if __name__=='__main__':html_report()
