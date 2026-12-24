from build11 import *
import markdown2
def read(n):return pd.read_csv('p11/'+n+'.csv')
c=read('components');s=read('absolute');b=read('bands');sen=read('sensitivity');cov=read('coverage')
def fmt(x,n=1,mul=100,suffix='%'):
    if not np.isfinite(x):return '—'
    return f'{x*mul:,.{n}f}'.replace(',','@').replace('.',',').replace('@','.')+suffix
def num(x):return fmt(x,0,1,'')
def dec(x):return fmt(x,4,1,'')
def table(head,rows):
    return '<div class="scroll"><table><thead><tr>'+''.join('<th>'+v+'</th>' for v in head)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+str(c)+'</td>' for c in row)+'</tr>' for row in rows)+'</tbody></table></div>'
def pick(df,m,k,g='cat',period='total'):return df[(df.area==m)&(df.scope==g)&(df.model==k)&(df.period==period)].iloc[0]
labels={'M':'Mercato','C':'Gruppo oltre il mercato','R':'Residuo · rete completa','L':'Residuo · contesto locale','D':'Residuo · storia propria','P':'Residuo · segni mescolati','Initial':'Residuo · pesi iniziali','R147':'Residuo · seme 147','R347':'Residuo · seme 347'}
tags={'AUC':'AUC residua oltre 0,5','vsHalf':'Brier contro 0,25','vsPerm':'Brier contro segni mescolati','vsOwn':'Brier contro storia propria','vsLocal':'Brier contro contesto locale','absVsP10':'Brier assoluto contro P10','absVsMC':'Brier assoluto contro MC','recVsP10':'Richiamo contro P10'}
style="""*{box-sizing:border-box}body{margin:0;color:#153245;background:#eff3f4;font:16px/1.53 system-ui,sans-serif}main{max-width:1020px;background:white;padding:clamp(16px,5vw,54px);margin:auto}header{font-weight:bold;font-size:12px;letter-spacing:1.6px;color:#086558;border-bottom:1px solid #b9d1cf;padding-bottom:14px}h1{font-size:clamp(29px,4vw,47px);line-height:1.1;letter-spacing:-.03em}h2{font-size:24px;line-height:1.23;margin-top:1.7em;border-top:1px solid #bbcdcf;padding-top:20px}h3{font-size:18px;margin:1.4em 0 .4em}a{color:#006952}.scroll{overflow-x:auto;margin:14px 0 18px}table{border-collapse:collapse;font-variant-numeric:tabular-nums;width:100%;font-size:14px}th,td{text-align:right;border-bottom:1px solid #dce5e8;padding:8px}td{white-space:nowrap}th{font-weight:600;background:#173447;color:white}th:first-child,td:first-child{text-align:left}tbody tr:nth-child(even){background:#f1f5f6}details{margin:18px 0;border:1px solid #c8d7dc;padding:0 16px 12px;border-radius:8px}summary{cursor:pointer;font-size:19px;color:#065e58;font-weight:650;padding:13px 0}article{display:flex;gap:12px;flex-wrap:wrap}section{flex:1;min-width:210px;background:#f2f6f7;padding:15px}section b{font-size:17px}small{color:#445a68}section div{margin-top:5px;font-size:14px}section strong{float:right}i{display:flex;background:#dfe6e9;height:12px;margin:4px 0 8px}em{display:block;height:100%}li{margin:8px 0}code{overflow-wrap:anywhere}p{max-width:84ch} @media print{body{font-size:10pt}main{padding:0}th{color:#122e40}section,table,tr{break-inside:avoid}h2,h3{break-after:avoid}}"""
md=Path('p11/README.md').read_text();top,body=md.split('## ',1)
out=['<!DOCTYPE html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Perseo · L04P11</title><style>'+style+'</style><main><header>PERSEO ETF &nbsp; / &nbsp; L04P11 &nbsp; / &nbsp; 24 DIC 2026</header>',markdown2.markdown(top),'<h3>Estremi segnalati nella direzione corretta su 100 reali</h3><article>']
for m in areas:
    v=pick(s,m,'MCR')
    out.append(f'<section><b>{m}</b><br><small>{num(v.extremes)} estremi osservati</small>')
    for k,title,color in [('P10','P10','#526774'),('MC','Senza residuo','#387db1'),('MCR','Con residuo','#006958')]:
        v=pick(s,m,k)
        out.append(f'<div>{title}<strong>{fmt(v.recall,2)}</strong></div><i><em style="background:{color};width:{v.recall*100:.5f}%"></em></i>')
    out.append('</section>')
out.append('</article><small>Scala 0–100%. Stesse date, stessi allarmi, pari peso per mese.</small>')
out.append(markdown2.markdown('## '+body,extras=['tables']).replace('<table>','<div class="scroll"><table>').replace('</table>','</table></div>'))
out.append('<h2>Controlli e dettaglio per area</h2>')
for m in areas:
    out.append('<details'+(' open' if m=='TR' else '')+'><summary>'+m+' · Componenti, allarmi e stabilità</summary>')
    rows=[]
    for k,name in labels.items():
        v=pick(c,m,k)
        rows.append([name,num(v.n),fmt(v.BA,2),dec(v.Brier),dec(v.AUC),num(v.auc_months)])
    out.append('<h3>Componenti del rendimento a 20 sedute</h3>'+table(['Modello','Esiti','BA','Brier','AUC','Mesi AUC'],rows))
    out.append('<p>L’AUC richiede entrambi i segni nello stesso mese. Per il mercato i segni sono quasi sempre concordi e i pochi casi confrontabili non consentono conclusioni solide.</p>')
    rows=[]
    for k in ['P10','B','MC','MCR']:
        v=pick(s,m,k)
        rows.append([k,dec(v.AUC),dec(v.Brier),fmt(v.recall,2),fmt(v.precision,2),fmt(v.negR,2),fmt(v.posR,2),fmt(v.opposite,2),fmt(v.missed,2)])
    out.append('<h3>Segno degli estremi assoluti</h3>'+table(['Modello','AUC','Brier','Richiamo','Precisione','Rich. −','Rich. +','Opposti','Persi'],rows))
    out.append(table(['Modello','Corretti','Opposti','Persi','Falsi allarmi'],[[k,num(v.nn+v.pp),num(v.np+v.pn),num(v.nc+v.pc),num(v.cn+v.cp)] for k in ['P10','B','MC','MCR'] for v in [pick(s,m,k)]]))
    rows=[]
    for g,per,title in [('cat','2024','2024'),('cat','2025','2025'),('cat','2026','2026 fino a ottobre'),('cat','disjoint','Date distanziate'),('local','total','Gruppo valido'),('A2','total','Decile A2')]:
        v=pick(c,m,'R',g,per);x,y,z=[pick(s,m,k,g,per) for k in ['P10','MC','MCR']]
        rows.append([title,num(v.n),dec(v.AUC),dec(v.Brier),fmt(x.recall,2),fmt(y.recall,2),fmt(z.recall,2)])
    out.append('<h3>Stabilità del residuo e richiamo assoluto</h3>'+table(['Campione','Esiti R','AUC R','Brier R','P10','MC','MCR'],rows))
    rows=[]
    for k,tag in tags.items():
        z=b[(b.area==m)&(b.metric==k)].sort_values('L')
        rows.append([tag,dec(z.adv.iloc[0])]+[dec(x.lo)+' / '+dec(x.hi) for x in z.itertuples()]+['Sì' if z.passes.min() else 'No'])
    out.append('<h3>Contrasti appaiati per mese</h3><p>Un valore positivo favorisce la rete completa. Intervalli simultanei per otto confronti. L’ultima colonna include i controlli omettendo ciascun anno.</p>'+table(['Vantaggio','Stima','Blocchi di 3 mesi','Blocchi di 6 mesi','Superato'],rows)+'</details>')
out.append('</main></html>')
Path('Perseo_L04P11.html').write_text(''.join(out))
