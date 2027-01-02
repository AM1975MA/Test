"""Rapporto HTML autosufficiente. Dalla radice di replica con la directory pr3."""
import html,sys,re
from pathlib import Path
import numpy as np,pandas as pd
base,dest=sys.argv[1:];assert base.startswith('https://') and base.endswith('/')
groups=Path('pr4/README.md').read_text().strip().split('\n\n')
months=pd.read_csv('priv4/mesi.csv').query("area=='TR' and sc=='v2'").copy()
with np.load('priv4/ombra.npz') as data:
    t=months[months['mod']=='WB'].copy()
    t['mod']='WB2';t['r']=100*np.expm1(data['TRWB2'])
    months=pd.concat([months,t],ignore_index=True)
style="""
*{box-sizing:border-box}body{margin:0;background:#f5f5ef;color:#14323b;font:17px/1.53 system-ui,sans-serif;font-variant-numeric:tabular-nums}main,header>div{max-width:980px;margin:auto;padding:0 40px}
header{background:#0b3239;color:#fff;padding:36px 0 24px;border-top:6px solid #e8af58}
header p{max-width:750px;color:#e5f2ee}header strong{color:white}small{font-size:12px;letter-spacing:1.5px;font-weight:650}header small{color:#99e5d7}
h1,h2{letter-spacing:-.036em;line-height:1.1}h1{font-size:clamp(35px,6vw,60px);margin:18px 0}
h2{font-size:clamp(26px,4vw,36px);margin:0 0 16px}section{padding:30px 0 16px;border-bottom:1px solid #c9d4cf}
a{color:#02635d;text-underline-offset:3px}p{margin:0 0 16px;max-width:83ch}strong{font-weight:680}
nav{display:flex;gap:6px 19px;flex-wrap:wrap;padding:16px 0 0;font-size:14px}nav a{text-decoration:none;font-weight:650}
.table{margin:19px 0;border-radius:6px;overflow:auto;background:white;border:1px solid #d5dfd9}
table{width:100%;border-spacing:0;border-collapse:collapse;font-size:15px;line-height:1.4}th,td{padding:13px 10px;text-align:right}td{white-space:nowrap}th:first-child{text-align:left}
thead{color:white;background:#16434a}tbody tr+tr{border-top:1px solid #d8e3df}tbody tr:nth-child(even){background:#edf4f1}td strong{color:#006052}label{cursor:pointer;background:#e4eeea;padding:7px 12px;display:inline-block;margin:2px 2px 6px 0;border-radius:5px;font-weight:600;font-size:14px}
input{position:absolute;opacity:0}input:checked+label{background:#14454b;color:white}input:focus-visible+label{outline:2px solid #ae5300}
.box,.chart{display:none}.box{padding-top:7px}.chart{background:white;border-radius:8px;padding:12px;margin:6px 0 12px}
svg{display:block;width:100%;height:auto}summary{cursor:pointer;font-weight:660;color:#006052}.leg{font-size:14px;display:flex;gap:18px;font-weight:650;flex-wrap:wrap}.muted{color:#4a6368;font-size:14px}
@media(max-width:660px){main,header>div{padding:0 16px}body{font-size:16px}header{padding:23px 0 12px}th,td{font-size:12px;padding:10px 6px}label{padding:7px 8px;font-size:13px}.chart{padding:7px}.leg{gap:7px;font-size:13px}section{padding:23px 0 15px}}
@media print{body{background:white;font-size:10pt}header,thead{print-color-adjust:exact}section{break-inside:avoid}nav,label,details{display:none}header>div,main{padding:0}table{font-size:9pt}}
"""
def inline(s):
    s=html.escape(s,quote=False)
    s=re.sub(r'\[([^\]]+)\]\(([^)]+)\)',lambda m:'<a href="'+('' if m[2].startswith('https:') else base)+m[2]+'">'+m[1]+'</a>',s)
    return re.sub(r'\*\*(.*?)\*\*',r'<strong>\1</strong>',s)
def table(g):
    rows=[[inline(s.strip()) for s in r.strip('|').split('|')] for r in g.split('\n')]
    assert all(len(row)==len(rows[0]) for row in rows)
    b='<div class="table"><table><thead><tr>'+''.join('<th scope="col">'+c+'</th>' for c in rows[0])+'</tr></thead><tbody>'
    for r in rows[2:]:b+='<tr><th scope="row">'+r[0]+'</th>'+''.join('<td>'+s+'</td>' for s in r[1:])+'</tr>'
    return b+'</tbody></table></div>'
def pct(y):return f'{y:+.2f}%'.replace('.',',').replace('-','−')
def radio(k,ix,txt,first=False):
    return f'<input type="radio" name="{k}" id="{ix}"'+(' checked' if first else '')+f'><label for="{ix}">{txt}</label>'
css='';tabs='';boxes=''
for j,k0 in enumerate(['G6B','RQK','W','WB2']):
    sc='m'+str(j)
    tabs+=radio('rit',sc,'WB e '+k0.replace('W','G3-W') if k0=='W' else 'WB e '+k0,j==0)
    css+=f'#{sc}:checked~.b{sc}'+'{display:block}'
    boxes+=f'<div class="box b{sc}">'
    charts=''
    for block in (22,47,13,82):
        ix=sc+'m'+str(block)
        boxes+=radio(sc,ix,str(block)+' mesi',block==22)
        css+=f'#{ix}:checked~.v{ix}'+'{display:block}'
        a=months[months['mod'].isin([k0,'WB'])]
        if block!=82:a=a[a.blocco==block]
        x=a.pivot(index='mese',columns='mod',values='r')[[k0,'WB']]
        v=np.vstack((np.zeros((1,2)),np.cumsum(np.log1p(x.values/100),axis=0)))
        assert v.shape==(block+1,2)
        lo,hi=v.min(),v.max()
        X=lambda u:83+u*632/block
        Y=lambda r:24+217*(hi-r)/(hi-lo)
        col=['#9c500d','#007769']
        b=f'<div class="chart v{ix}"><div class="leg">'+''.join(f'<span style="color:{col[k]}">{t} {pct(100*np.expm1(v[-1,k]))}</span>' for k,t in enumerate(x.columns))+'</div>'
        b+=f'<svg viewBox="0 0 750 287" role="img" aria-label="Rendimento cumulato di {k0} e WB per i {block} mesi, scala logaritmica">'
        for r in np.linspace(lo,hi,5):
            yp=Y(r)
            b+=f'<path d="M83 {yp}H715" stroke="#dbe4e1"/><text x="77" y="{yp+6}" font-size="17" text-anchor="end" fill="#35525a">{100*np.expm1(r):.0f}%</text>'
        if lo<0<hi:b+=f'<path d="M83 {Y(0)}H715" stroke="#87989a" stroke-dasharray="4 4"/>'
        for k in range(2):
            pts=' '.join(f'{X(l):.1f},{Y(t):.1f}' for l,t in enumerate(v[:,k]))
            b+=f'<polyline points="{pts}" fill="none" stroke="{col[k]}" stroke-width="{4-k}" stroke-linejoin="round"'+(' stroke-dasharray="8 4"' if not k else '')+'/>'
        for l in np.linspace(1,block,5,dtype=int):
            b+=f'<text x="{X(l):.1f}" y="270" font-size="17" text-anchor="middle" fill="#35525a">{x.index[l-1][5:]}/{x.index[l-1][2:4]}</text>'
        b+='</svg><details><summary>Confronto mese per mese</summary>'
        b+=table(f'| Mese | {k0} | WB | Scarto in punti |\n|---|---|---|---|\n'+'\n'.join(f'|{d}|{pct(g)}|{pct(r)}|{pct(r-g)[:-1]}|' for d,(g,r) in zip(x.index,x.values)))
        charts+=b+'</details></div>'
    boxes+=charts+'</div>'
panel='<section id="grafici"><h2>Il confronto mese per mese</h2>'+tabs+boxes+'<p class="muted">Rendimenti cumulati su scala logaritmica. Ogni gruppo riparte da zero e concatena soltanto i mesi selezionati in ordine cronologico, con uguale spazio per ogni mese. Il pannello degli 82 mesi mostra il percorso completo. WB in verde continuo. Il termine di confronto è in ocra tratteggiato. Tutti gli scarti mensili sono calcolati come WB meno il termine di confronto.</p></section>'
s='<!doctype html><html lang="it"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Perseo ETF · PR4</title><style>'+style+css+'</style></head><body><header id="inizio"><div><small>PERSEO ETF　/　PR4　/　02.01.2027</small><h1>G6B con il limite di volume all’1%</h1><p>'+inline(groups[1])+'</p></div></header><main><nav><a href="#grafici">Grafici</a>'+''.join(f'<a href="#s{i+1}">{t}</a>' for i,t in enumerate(['Risultato','Precedenti','Liquidità','Due cambi','Stabilità','Replica']))+'</nav>'
cnt=0
for g in groups[2:]:
    if g.startswith('## '):
        if cnt:s+='</section>'
        if cnt==1:s+=panel
        cnt+=1;s+=f'<section id="s{cnt}"><h2>'+inline(g[3:])+'</h2>'
    elif g.startswith('|'):s+=table(g)
    else:s+='<p>'+inline(g)+'</p>'
assert cnt==6
Path(dest).write_text(s+'</section><p><a href="#inizio">Torna in alto</a></p></main></body></html>')
