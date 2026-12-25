from pathlib import Path
import numpy as np,pandas as pd,subprocess,re,os,html
R=Path('et208')
md=(R/'README.md').read_text()
get=lambda m:subprocess.check_output(['pandoc','-f','gfm','-t','html','--wrap=none'],input=m.encode()).decode()
style="""body{font:17px/1.58 system-ui,sans-serif;color:#142938;background:#f5f7f8;margin:0}main{max-width:980px;background:white;padding:4% 5%;margin:0 auto}header{font-weight:720;letter-spacing:2px;color:#0c7468;font-size:13px;border-bottom:3px solid;margin-bottom:26px;padding-bottom:12px}h1{font-size:clamp(29px,4vw,47px);line-height:1.13;letter-spacing:-.04em;margin:0 0 15px}h2{font-size:25px;line-height:1.25;margin:1.7em 0 .4em;border-top:1px solid #c0d0d5;padding-top:1em}strong,a{color:#006d65}li{margin:12px 0}article{padding:10px 19px;background:#eff8f6;border-left:4px solid #098777}nav{display:flex;flex-wrap:wrap;gap:14px}small,figcaption,nav{font-size:14px;color:#455f6c}summary,button{cursor:pointer;font:inherit;color:#06655e;font-weight:650}summary{padding:13px 0}button{font-size:14px;background:white;border:1px solid #006d65;border-radius:20px;padding:7px 13px;margin:4px 2px}button.on{color:white;background:#006d65}.scroll{overflow:auto}table{width:100%;border-collapse:collapse;font-size:15px;white-space:nowrap;font-variant-numeric:tabular-nums}td,th{padding:9px 10px;text-align:right;border-bottom:1px solid #d6e0e4}td:first-child,th:first-child{text-align:left}th{background:#193749;color:white}tr:nth-child(even){background:#f3f6f7}tr.main{background:#d9f1eb;font-weight:bold}figure{margin:20px 0 8px}svg{display:block;width:100%;height:auto}details{margin-top:15px;border-top:1px solid #bacbd2}a{overflow-wrap:anywhere}p{margin:12px 0}.plot{font:15px system-ui}.key{display:inline-block;padding-right:14px;font-weight:700;font-size:14px}@media(max-width:550px){body{font-size:16px}th,td{font-size:13px;padding:8px}h2{font-size:21px}}@media print{body{background:white;font-size:11pt}main{padding:0}button,nav{display:none}.scroll{overflow:visible}table{white-space:normal;font-size:9pt}figure,tr,h2{break-inside:avoid}h2{break-after:avoid}}"""
body='<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Perseo · ET208</title><style>'+style+'</style><main><header>PERSEO &nbsp; / &nbsp; ETF &nbsp; · &nbsp; ET208 &nbsp; / &nbsp; 25 DIC 2026</header>'
body+='<h1>Il ranking locale migliora.<br>Gli equivalenti USA riducono il rendimento.</h1><article>'+get(md.split('\n\n')[2])+'</article>'
body+='<p><small>Trade Republic · simulazione su 10.000 € · 82 mesi fino a ottobre 2026 · imposte escluse</small></p>'
body+='<nav><a href="#ris">Conti</a><a href="#storia">105 decisioni</a><a href="#misure">Componenti</a><a href="#audit">Controlli</a><a href="https://github.com/AM1975MA/Test/blob/eea20064b6e57cacea64dd31d36d0c5b94eae588/research/perseo_20261124/et/et208/PIANO.md">Piano iniziale</a></nav>'
body+='<h2 id="ris">Confronto a parità di gestione U-A</h2><p>Il test esterno inizia a marzo 2022. I primi 26 mesi servono ad accumulare esempi e previsioni verificabili. Il grafico riporta le curve mensili alla stessa base, conservando le posizioni del conto.</p>'
w=pd.read_csv(R/'mesi_log.csv.gz').query('paniere==0 and modello=="U-A" and scenario=="base"').set_index('variante')
colors={'NE1':'#be4818','A':'#305787','NL1':'#00796c','RL0':'#82589c'}
keys={'NE1':'NE1 completo','A':'A precedente','NL1':'NL1 locale','RL0':'RL0 Ridge fisso'}
body+='<figure>'+''.join(f'<span class="key" style="color:{c}">● {keys[k]}</span>' for k,c in colors.items())+'<p><button class="on" onclick="vista(0)">56 mesi esterni</button><button onclick="vista(1)">82 mesi totali</button></p>'
for index,start in enumerate([26,0]):
    a=w.loc[list(colors)].iloc[:,3:].to_numpy(dtype=float)[:,start:];assert a.shape==(4,82-start)
    values=np.c_[np.ones(4),np.exp(np.cumsum(a,axis=1))]*100
    hi=np.ceil(values.max()/50)*50;sc=lambda v:300-v/hi*280
    body+=f'<div class="graph" {"hidden" if index else ""}><svg viewBox="0 0 820 341" class="plot" role="img" aria-label="Patrimonio mensile indicizzato a 100">'
    for y in np.arange(0,hi+1,50):
        body+=f'<path d="M47 {sc(y)}H767" stroke="#cfdbdf"/><text x="40" y="{sc(y)+5}" text-anchor="end" fill="#435967">{int(y)}</text>'
    x=np.linspace(47,767,values.shape[1])
    for j in range(0,len(x),12):
        body+=f'<text x="{x[j]}" y="326" text-anchor="middle" fill="#435967">{2020+start//12+j//12}</text>'
    for k,v in zip(colors,values):
        pts=' '.join(f'{u:.2f},{sc(t):.2f}' for u,t in zip(x,v))
        bump=(8 if k=='A' else -6 if k=='NL1' else 0) if index else 0
        body+=f'<polyline stroke="{colors[k]}" fill="none" stroke-width="3" points="{pts}"/><text x="774" y="{sc(v[-1])+5+bump}" fill="{colors[k]}" font-weight="bold">{v[-1]:.0f}</text>'
    body+='</svg></div>'
body+='<figcaption>Indice iniziale 100. C resta separata perché dipende dagli ingressi storici. RL0 è un controllo a penalità fissa, scelto nel piano di prova. Il suo rendimento elevato si accompagna a un calo del 41,64%.</figcaption></figure>'
body+='<script>function vista(k){document.querySelectorAll(".graph").forEach((a,i)=>a.hidden=i!==k); document.querySelectorAll("button").forEach((a,i)=>a.classList.toggle("on",i===k))}</script>'
def tab(t):return '<div class="scroll">'+t.replace('<tr class="even">\n<td>NE1','<tr class="main">\n<td>NE1')+'</div>'
parts=md.split('\n## ')
body+=tab(get(parts[5].split('\n',1)[1].split('\n\n10.738')[0]))
body+=get('10.738'+parts[5].split('\n\n10.738')[1])
body+='<h2 id="storia">1. Ricostruzione delle 105 decisioni</h2>'+get(parts[1].split('\n',1)[1])
body+=get('## '+parts[2])
a=pd.read_csv(R/'storia/traccia105.csv');h=np.load(R/'f7/coppie.npz');cat=np.load('tmp12/prices_TR.npz')['tickers']
names=cat[h['C_post'][-1]];assert (cat[h['C_pre'][-1]]==a[['a','b']].values).all()
s=pd.DataFrame({'Piano':a.date,'Noto al':a.known,'Tipo':a.kind.map({'M':'Mensile','R':'Revisione'}),'U109 prima di F7':a.a+' · '+a.b,'U109 dopo F7':[' · '.join(v) if tuple(v)!=(x,y) else 'Invariato' for v,x,y in zip(names,a.a,a.b)],'Piano A':a.piano,'A prima di F7':a.AP1+' · '+a.AP2})
body+='<details><summary>Consulta le 105 decisioni e i codici ISIN</summary><small>Ogni piano A è indicato alla sua data effettiva. Per il confronto si attende la più tarda fra le due date.</small>'+tab(s.to_html(index=False,border=0))+'</details>'
for j,id in [(3,'misure'),(4,'audit')]:
    body+=f'<h2 id="{id}">'+parts[j].split('\n')[0]+'</h2>'+get(parts[j].split('\n',1)[1])
f=pd.read_csv(R/'fold.csv').iloc[:,:7].fillna('—');f.scelta=f.scelta.map({-1:'Avvio',0:'0,01',1:'0,1',2:'1'});f.columns=['Data','Ultima chiusura','Mesi fit','Mesi interni','Ultimo esito','Sedute','Penalità']
body+='<details><summary>Consulta gli 82 aggiornamenti mensili</summary>'+tab(f.to_html(index=False,border=0))+'</details>'
body+='<h2>Legenda del pacchetto di replica</h2>'+get(parts[6].split('\n\n')[-1])+'</main></html>'
body=re.sub(r'<a href="(?!https://|#)[^"]+">([^<]+)</a>',r'\1',body)
Path('/mnt/data/Perseo_ET208.html').write_text(body)
