from pathlib import Path
import pandas as pd,markdown2,json,re
p=Path('p5')
base='https://github.com/AM1975MA/Test/blob/332430c49ab89bc0422123d4e42f16b414b75108/research/perseo_20261124/et/l04p5/'
body=markdown2.markdown((p/'README.md').read_text(),extras=['tables'])
body=re.sub(r'href="([^":]+\.(?:csv|txt|md))"',lambda a:'href="'+base+a[1]+'"',body)
body=re.sub(r'<h1>.*?</h1>', '', body, count=1)
body=body.replace('<table>','<div class="scroll"><table>').replace('</table>','</table></div>')

head="""<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Perseo ETF · L04P5</title>
<style>
*{box-sizing:border-box}body{margin:0;color:#163044;background:#f2f5f5;font:16px/1.58 system-ui,sans-serif;font-variant-numeric:tabular-nums}main{max-width:1070px;margin:auto;padding:20px}header{background:#102e43;color:white;border-radius:20px;padding:clamp(20px,4vw,50px)}header small{font-weight:bold;letter-spacing:2px;color:#92e0d2}h1{font-size:clamp(30px,5vw,47px);max-width:820px;line-height:1.08;letter-spacing:-.03em}header p{max-width:750px;color:#d7e8ef}h2,h3{line-height:1.22;letter-spacing:-.02em}h2{font-size:26px;margin:6px 0 16px}article h2,article h3{margin-top:32px;padding-top:24px;border-top:1px solid #d6e5e9}h3{font-size:21px}article,section{margin:18px 0;background:white;border-radius:18px;padding:clamp(15px,3vw,34px)}.grid{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}.grid>div{background:#f2f7f7;border-radius:10px;padding:14px}.grid strong{float:right;color:#087164}svg{display:block;width:100%;margin:12px 0}a{color:#006c65;text-underline-offset:3px}label{display:inline-grid;gap:3px;margin:5px 13px 10px 0;font-weight:600;font-size:14px}select,input{font:inherit;background:#edf5f5;color:#10354e;border:1px solid #bdd2d5;border-radius:6px;padding:8px;accent-color:#077268}small{color:#546d79}table{width:100%;border-collapse:collapse;font-size:14px;text-align:right}th,td{border-bottom:1px solid #dce5ec;padding:9px 10px}th{background:#153952;color:#fff;line-height:1.2;font-size:13px}td:first-child,th:first-child{text-align:left;white-space:nowrap}tr:nth-child(even){background:#f2f7f7}.scroll{overflow:auto}#note{background:#fff3dc;border-left:4px solid #dc8c25;padding:12px;margin:16px 0}#compare td:last-child{font-weight:700;color:#116054}.tip{font-size:14px}summary{cursor:pointer;font-weight:bold;color:#086459;padding:14px 0}@media(max-width:680px){main{padding:10px}.grid{grid-template-columns:1fr}td,th{padding:8px 6px}body{font-size:15px}}@media print{body{font-size:11pt;background:white}main,article,section{padding:0}header{color:#123;background:white;padding:0}header p,header small{color:#123}table{font-size:9pt}th{color:#123}tr,.grid{break-inside:avoid}a{color:inherit}.scroll{overflow:visible}}
#compare td:last-child{color:inherit}tr.sel td{background:#d7efe8;font-weight:700}.grid b{display:block;font-size:34px;line-height:1.35}.grid p{font-size:14px;margin:0}#compare td:nth-child(2){min-width:100px}td i{display:block;border-radius:4px;height:4px;margin:3px 0;background:#087868}td.warn{color:#a03915}td.warn i{background:#c64e25}
@media(max-width:680px){.grid{grid-template-columns:repeat(3,minmax(0,1fr));gap:5px}.grid>div{padding:9px}.grid b{font-size:23px}.grid p{font-size:12px}label,select{max-width:100%}} 
.tile{display:inline-grid;place-items:center;font-size:12px;width:100%;height:24px;border-radius:4px;font-weight:700;color:white}.ok{background:#087567}.no{background:#aa3922}.fp{background:#f9c363;color:#573900}.quiet{background:#e2ecee;color:#637783}.yr{display:grid;grid-template-columns:46px repeat(12,minmax(0,1fr));gap:4px;align-items:center;margin:5px 0;font-size:12px;text-align:center}.key{display:flex;flex-wrap:wrap;gap:8px 14px;font-size:13px;margin:12px 0 18px}.key .tile{width:24px}.years{max-width:680px}h3{margin:18px 0 8px}article th{min-width:72px}article td:first-child{white-space:normal}summary{min-height:44px}.yr .tile{cursor:default}@media(max-width:570px){.yr{gap:2px;grid-template-columns:34px repeat(12,minmax(0,1fr));font-size:11px}.yr .tile{font-size:11px}.grid b{font-size:21px}}@media print{.tile{print-color-adjust:exact}details{display:none}}
</style><main><header><small>PERSEO ETF &nbsp; / &nbsp; L04P5 &nbsp; · &nbsp; 24 DIC 2026</small><h1>La geometria delle correlazioni anticipa le inversioni?</h1><p>Su TR il filtro evita 43 falsi cambi, ma riconosce 22 inversioni in meno. Manteniamo il segnale di settore.</p></header>
<section><h2>TR · Cosa cambia rispetto al settore</h2><div class="grid"><div><b>325 → 282</b><p>Falsi cambi su 852 coppie stabili</p></div><div><b>148 → 76</b><p>Cambi da giusto a errato</p></div><div><b>146 → 124</b><p>Inversioni colte su 584 reali</p></div></div><p id="note">Delle 146 inversioni già colte, il filtro ne mantiene 95. Altre 29 si aggiungono perché migliora la previsione del primo segno della coppia.</p></section>
<section><h2>Il calendario degli allarmi</h2><p>Ogni casella rappresenta una previsione emessa prima dell’apertura per le 20 sedute successive. Il calendario mostra il cambio di sincronizzazione. Apri i dettagli per confrontarlo con il cambio della maggioranza dei rialzi.</p>
<div class="key"><span><span class="tile ok">✓</span> Cambio previsto</span><span><span class="tile no">×</span> Cambio mancato</span><span><span class="tile fp">!</span> Falso allarme</span><span><span class="tile quiet">·</span> Stabilità prevista</span></div>"""
df=pd.read_csv(p/'outcomes.csv')
cal=''
classes={(1,1):('ok','✓','Cambio previsto'),(1,0):('no','×','Cambio mancato'),(0,1):('fp','!','Falso allarme'),(0,0):('quiet','·','Stabilità prevista')}
for area,dfm in df.groupby('m',sort=False):
    assert len(dfm)==34
    cal+=f'<h3>{area}</h3><div class="years"><div class="yr"><span></span>'+''.join(f'<b>{z}</b>' for z in 'Gen Feb Mar Apr Mag Giu Lug Ago Set Ott Nov Dic'.split())+'</div>'
    rows=''
    for year,dy in dfm.groupby(dfm.date.str[:4]):
        cal+=f'<div class="yr"><b>{year}</b>'
        for r in dy.itertuples():
            dt=pd.Timestamp(r.date).strftime('%d/%m/%Y')
            prob=lambda x: f'{x*100:.1f}%'.replace('.',',')
            c,s,word=classes[r.changed,int(r.p_sync>=.5)]
            label=f'{dt} · {word} · {prob(r.p_sync)}'
            cal+=f'<span class="tile {c}" title="{label}" aria-label="{label}">{s}</span>'
            rows+=f'<tr><td>{dt}</td><td>{r.n}</td><td>{prob(r.n/r.panel)}</td><td>{prob(r.p_sync)}</td><td>{["No","Sì"][r.changed]}</td><td>{prob(r.p_turn)}</td><td>{["No","Sì"][r.turn]}</td></tr>'
        cal+='</div>'
    cal+=f'</div><details><summary>{area} · Probabilità, esiti e copertura delle 34 date</summary><div class="scroll"><table><thead><tr><th>Data</th><th>ETF</th><th>Copertura</th><th>Prob. sincronizzazione¹</th><th>Cambio reale</th><th>Prob. direzione¹</th><th>Cambio reale</th></tr></thead><tbody>{rows}</tbody></table></div><small>¹ Probabilità di transizione stimata dal modello completo G. Copertura riferita alla rosa disponibile alla data.</small></details>'
out=head+cal+'</section><article>'+body+'</article></main></html>'
Path('Perseo_L04P5.html').write_text(out)

