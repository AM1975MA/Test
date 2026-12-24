from pathlib import Path
import pandas as pd,re,html
p=Path('p6')
base='https://github.com/AM1975MA/Test/blob/1453a51c0afa3ee0d4093808d824481182f91c4f/research/perseo_20261124/et/l04p6/'
head="""<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Perseo ETF · L04P6</title>
<style>
*{box-sizing:border-box}body{margin:0;color:#163044;background:#f2f5f5;font:16px/1.58 system-ui,sans-serif;font-variant-numeric:tabular-nums}main{max-width:1070px;margin:auto;padding:20px}header{background:#102e43;color:white;border-radius:20px;padding:clamp(20px,4vw,50px)}header small{font-weight:bold;letter-spacing:2px;color:#92e0d2}h1{font-size:clamp(30px,5vw,47px);max-width:820px;line-height:1.08;letter-spacing:-.03em}header p{max-width:750px;color:#d7e8ef}h2,h3{line-height:1.22;letter-spacing:-.02em}h2{font-size:26px;margin:6px 0 16px}article h2,article h3{margin-top:32px;padding-top:24px;border-top:1px solid #d6e5e9}h3{font-size:21px}article,section{margin:18px 0;background:white;border-radius:18px;padding:clamp(15px,3vw,34px)}.grid{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}.grid>div{background:#f2f7f7;border-radius:10px;padding:14px}.grid strong{float:right;color:#087164}svg{display:block;width:100%;margin:12px 0}a{color:#006c65;text-underline-offset:3px}label{display:inline-grid;gap:3px;margin:5px 13px 10px 0;font-weight:600;font-size:14px}select,input{font:inherit;background:#edf5f5;color:#10354e;border:1px solid #bdd2d5;border-radius:6px;padding:8px;accent-color:#077268}small{color:#546d79}table{width:100%;border-collapse:collapse;font-size:14px;text-align:right}th,td{border-bottom:1px solid #dce5ec;padding:9px 10px}th{background:#153952;color:#fff;line-height:1.2;font-size:13px}td:first-child,th:first-child{text-align:left;white-space:nowrap}tr:nth-child(even){background:#f2f7f7}.scroll{overflow:auto}#note{background:#fff3dc;border-left:4px solid #dc8c25;padding:12px;margin:16px 0}#compare td:last-child{font-weight:700;color:#116054}.tip{font-size:14px}summary{cursor:pointer;font-weight:bold;color:#086459;padding:14px 0}@media(max-width:680px){main{padding:10px}.grid{grid-template-columns:1fr}td,th{padding:8px 6px}body{font-size:15px}}@media print{body{font-size:11pt;background:white}main,article,section{padding:0}header{color:#123;background:white;padding:0}header p,header small{color:#123}table{font-size:9pt}th{color:#123}tr,.grid{break-inside:avoid}a{color:inherit}.scroll{overflow:visible}}
#compare td:last-child{color:inherit}tr.sel td{background:#d7efe8;font-weight:700}.grid b{display:block;font-size:34px;line-height:1.35}.grid p{font-size:14px;margin:0}#compare td:nth-child(2){min-width:100px}td i{display:block;border-radius:4px;height:4px;margin:3px 0;background:#087868}td.warn{color:#a03915}td.warn i{background:#c64e25}
@media(max-width:680px){.grid{grid-template-columns:repeat(3,minmax(0,1fr));gap:5px}.grid>div{padding:9px}.grid b{font-size:23px}.grid p{font-size:12px}label,select{max-width:100%}} 
.tile{display:inline-grid;place-items:center;font-size:12px;width:100%;height:24px;border-radius:4px;font-weight:700;color:white}.ok{background:#087567}.no{background:#aa3922}.fp{background:#f9c363;color:#573900}.quiet{background:#e2ecee;color:#637783}.yr{display:grid;grid-template-columns:46px repeat(12,minmax(0,1fr));gap:4px;align-items:center;margin:5px 0;font-size:12px;text-align:center}.key{display:flex;flex-wrap:wrap;gap:8px 14px;font-size:13px;margin:12px 0 18px}.key .tile{width:24px}.years{max-width:680px}h3{margin:18px 0 8px}article th{min-width:72px}article td:first-child{white-space:normal}summary{min-height:44px}.yr .tile{cursor:default}@media(max-width:570px){.yr{gap:2px;grid-template-columns:34px repeat(12,minmax(0,1fr));font-size:11px}.yr .tile{font-size:11px}.grid b{font-size:21px}}@media print{.tile{print-color-adjust:exact}details{display:none}}

.tag{color:#057368;font-size:12px;letter-spacing:1px;font-weight:bold}.num{font-variant-numeric:tabular-nums}th{white-space:normal}summary{border-top:1px solid #dce5ec}details{margin-top:5px}a{overflow-wrap:anywhere}td.bad{background:#ffeadf;color:#91350f}td.good{background:#c9f0e2;color:#035643}td i{min-width:0}td.v{min-width:70px}td.v i{background:#6389a2}td.v:nth-child(6) i{background:#0b806f}article p{max-width:90ch}.grid b{font-size:30px}nav{display:flex;flex-wrap:wrap;gap:14px;margin:12px 0;font-weight:600;font-size:14px}thead th:first-child{border-radius:8px 0 0 0}thead th:last-child{border-radius:0 8px 0 0}article td:first-child{white-space:normal}@media(max-width:600px){.grid b{font-size:21px}}@media print{details>.scroll,details>p{display:block}details{break-before:page}tr{break-inside:avoid}nav{display:none}}
</style><main><header><small>PERSEO ETF &nbsp; / &nbsp; L04P6 &nbsp; · &nbsp; 24 DIC 2026</small><h1>Quali gruppi di ETF anticipano le inversioni?</h1><p>TR, USA ed EU · 34 verifiche mensili per area · gennaio 2024 – ottobre 2026</p></header>
<section><span class="tag">TR · DECILE A2 · PROPAGAZIONE RISPETTO AL SETTORE</span><div class="grid"><div><b>325 → 323</b><p>Falsi cambi</p></div><div><b>146 → 127</b><p>Inversioni esatte</p></div><div><b>32 / 13</b><p>Perse / aggiunte</p></div></div><p id="note">Il 4 agosto 2026 spiega 26 delle 32 perdite TR. La maggioranza a cinque sedute aveva già cambiato verso. Il modello attribuiva alla svolta solo il 27,9%.</p>
<nav><a href="#gruppi">Tutti i gruppi</a><a href="#s2">Machine learning</a><a href="#s3">Stabilità del segno</a><a href="#s4">Controllo aggiuntivo</a><a href="#s5">Replica</a></nav></section>"""
def inline(line):
    s=html.escape(line)
    s=re.sub(r'\*\*(.*?)\*\*',r'<strong>\1</strong>',s)
    s=re.sub(r'`([^`]+)`',r'<code>\1</code>',s)
    return re.sub(r'\[(.*?)\]\(([^)]+)\)',lambda a:'<a href="'+('' if a[2].startswith('https:') else base)+a[2]+'">'+a[1]+'</a>',s)
def table(headers):
    return '<div class="scroll"><table><thead><tr>'+''.join('<th>'+inline(c)+'</th>' for c in headers)+'</tr></thead><tbody>'
end='</tbody></table></div>'
def row(vals):
    return '<tr>'+''.join('<td>'+inline(str(c))+'</td>' for c in vals)+'</tr>'
def num(x):return ('%+.4f'%x).replace('.',',')
def pct(x):return ('%.1f%%'%(100*x)).replace('.',',')
def grid():
    df=pd.read_csv(p/'leaders.csv')
    target=pd.read_csv(p/'targets.csv').query("g=='A2_dec' and scope=='extreme'")
    txt='<section id="gruppi"><h2>Le 27 combinazioni di area e gruppo</h2><p>Apri un’area per confrontare i tre orizzonti. Le barre indicano la quota di partenze seguite da una svolta della maggioranza esterna. Un Δ Brier negativo indica minore errore aggiungendo il gruppo. Nessuna combinazione supera tutti i criteri.</p>'
    for m in ['TR','USA','EU']:
        names='Tecnologia|Banche|Energia|Salute|Industria|Auto e componenti|Alimentari e bevande|Servizi di pubblica utilità|Risorse di base'.split('|')
        if m=='USA':names='Tecnologia|Finanziari|Energia|Salute|Industria|Consumi discrezionali|Beni essenziali|Servizi di pubblica utilità|Materiali'.split('|')
        txt+='<details '+('open' if m=='TR' else '')+'><summary>'+m+' · 9 gruppi</summary>'
        txt+=table(['Gruppo','Rinnovi validi','Partenze','5 sedute','10 sedute','20 sedute','Controllo a 20','Δ Brier','Banda a 6 mesi'])
        tt=table(['ETF guida','Mesi con / senza','Inversioni con partenza','Media per mese','Inversioni senza','Media per mese'])
        for name,r in zip(names,df[df.m==m].itertuples()):
            txt+=f'<tr><td><strong>{r.ticker}</strong><br><small>{name}</small></td><td>{r.valid}</td><td>{r.n}</td>'
            for v in [r.hits5,r.hits10,r.hits20]:
                txt+=f'<td class="v">{v}/{r.n}<i style="width:{100*v/r.n:.2f}%"></i></td>'
            color='good' if r.delta<0 else 'bad'
            txt+=f'<td>{r.base_hits20}/{r.base_n}</td><td class="{color}">{num(r.delta)}</td><td>{num(r.lo6)} a {num(r.hi6)}</td></tr>'
            x=target[(target.m==m)&(target.ticker==r.ticker)].set_index('signal')
            vals=[r.ticker,' / '.join(str(x.loc[k,'months']) if k in x.index else '0' for k in (1,0))]
            for k in (1,0):
                vals.extend([str(x.loc[k,'flips'])+'/'+str(x.loc[k,'n']),pct(x.loc[k,'avg'])] if k in x.index else ['—','—'])
            tt+=row(vals)
        txt+=end+'<h3>Inversioni dei singoli ETF esterni · A2</h3><p class="tip">Analisi esplorativa tra due estremi. La media pesa ugualmente i mesi e le famiglie al loro interno. Il trattino indica che mancano coppie valutabili.</p>'+tt+end
        txt+='<details><summary>Calendario delle 34 previsioni · '+m+'</summary>'+table(['Data','Rialzi precedenti','Rialzi successivi','Prob. senza gruppi','Prob. con gruppi','Cambio reale','Esatte perse','Esatte aggiunte'])
        for t in pd.read_csv(p/'concentration.csv').query('m==@m').itertuples():
            txt+=row([pd.Timestamp(t.date).strftime('%d/%m/%Y'),pct(t.before),pct(t.after),pct(t.C),pct(t.L),'Sì' if t.truth else 'No',t.lost,t.gained])
        txt+=end+'</details></details>'
    return txt+'</section>'
body='<article>';opened=False
for line in (p/'README.md').read_text().splitlines():
    if line.startswith('|'):
        a=[x.strip() for x in line.strip('|').split('|')]
        if a[0].startswith('---'):continue
        if not opened:body+=table(a);opened=True
        else:body+=row(a)
        continue
    if opened:body+=end;opened=False
    if not line or line.startswith('# '):continue
    if line.startswith('## '):
        if line.startswith('## 2'):body+='</article>'+grid()+'<article>'
        body+='<h2 id="s'+line[3]+'">'+inline(line[3:])+'</h2>'
    elif line.startswith('### '):body+='<h3>'+inline(line[4:])+'</h3>'
    else:body+='<p>'+inline(line)+'</p>'
Path('Perseo_L04P6.html').write_text(head+body+'</article></main></html>')
