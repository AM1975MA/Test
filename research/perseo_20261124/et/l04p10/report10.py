from select10 import *
import markdown2
def read(n):return pd.read_csv('p10/'+n+'.csv')
s=read('summary');c=read('confusion');b=read('bands');per=read('periods')
def fmt(x,n=1,mul=100,suffix='%'):
    if not np.isfinite(x):return '—'
    return f'{x*mul:,.{n}f}'.replace(',','@').replace('.',',').replace('@','.')+suffix
def num(x):return fmt(x,0,1,'')
def dec(x):return fmt(x,4,1,'')
def table(head,rows):
    return '<div class="scroll"><table><thead><tr>'+''.join('<th>'+v+'</th>' for v in head)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+str(c)+'</td>' for c in row)+'</tr>' for row in rows)+'</tbody></table></div>'
def pick(df,m,k,g='cat'):return df[(df.area==m)&(df.scope==g)&(df.model==k)].iloc[0]
labels={'P10':'P10 · Due reti','P9':'P9 · Rete unica','Fixed9':'Allarmi P9, segno P10','Shuffle':'Segni mescolati','Init':'Pesi iniziali','S147':'P10 · Seme 147','S347':'P10 · Seme 347'}
tags={'AUCvs9':'AUC segno contro P9','AUCvs50':'AUC segno sopra 0,5','Briervs9':'Brier segno contro P9','BriervsShuffle':'Brier segno contro segni mescolati','BriervsInit':'Brier segno contro pesi iniziali','Recallvs9':'Richiamo con segno contro P9','Precisionvs9':'Precisione con segno contro P9'}
style="""*{box-sizing:border-box}body{margin:0;color:#153245;background:#eff3f4;font:16px/1.53 system-ui,sans-serif}main{max-width:1020px;background:white;padding:clamp(16px,5vw,54px);margin:auto}header{font-weight:bold;font-size:12px;letter-spacing:1.6px;color:#086558;border-bottom:1px solid #b9d1cf;padding-bottom:14px}h1{font-size:clamp(29px,4vw,47px);line-height:1.1;letter-spacing:-.03em}h2{font-size:24px;line-height:1.23;margin-top:1.7em;border-top:1px solid #bbcdcf;padding-top:20px}h3{font-size:18px;margin:1.4em 0 .4em}a{color:#006952}.scroll{overflow-x:auto;margin:14px 0 18px}table{border-collapse:collapse;font-variant-numeric:tabular-nums;width:100%;font-size:14px}th,td{text-align:right;border-bottom:1px solid #dce5e8;padding:8px}td{white-space:nowrap}th{font-weight:600;background:#173447;color:white}th:first-child,td:first-child{text-align:left}tbody tr:nth-child(even){background:#f1f5f6}details{margin:18px 0;border:1px solid #c8d7dc;padding:0 16px 12px;border-radius:8px}summary{cursor:pointer;font-size:19px;color:#065e58;font-weight:650;padding:13px 0}article{display:flex;gap:12px;flex-wrap:wrap}section{flex:1;min-width:205px;background:#f2f6f7;padding:15px}section b{font-size:17px}small{color:#445a68}section div{margin-top:5px;font-size:14px}section strong{float:right}i{display:flex;background:#dfe6e9;height:14px;margin:4px 0 8px}em{display:block;height:100%}li{margin:8px 0}code{overflow-wrap:anywhere}p{max-width:84ch} @media print{body{font-size:10pt}main{padding:0}th{color:#122e40}section,table,tr{break-inside:avoid}h2,h3{break-after:avoid}}"""
md=Path('p10/README.md').read_text();top,body=md.split('## ',1)
out=['<!DOCTYPE html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Perseo · L04P10</title><style>'+style+'</style><main><header>PERSEO ETF &nbsp; / &nbsp; L04P10 &nbsp; / &nbsp; 24 DIC 2026</header>',markdown2.markdown(top),'<h3>Che cosa succede a 100 estremi reali</h3><article>']
for m in areas:
    v=pick(s,m,'P10')
    out.append(f'<section><b>{m}</b><br><small>{num(v.extremes)} estremi osservati</small>')
    for k in ['P9','P10']:
        v=pick(s,m,k)
        out.append(f'<div>{k}<strong>{fmt(v.signedRecall)} corretti</strong></div><i>')
        for val,color in [(v.signedRecall,'#006958'),(v.opposite,'#bf482c'),(v.missed,'#afbec9')]:
            out.append(f'<em style="background:{color};width:{val*100:.5f}%" title="{fmt(val)}"></em>')
        out.append('</i>')
    out.append('</section>')
out.append('</article><p><b style="color:#006958">■ Segno giusto</b> &nbsp; <b style="color:#b33a21">■ Segno opposto</b> &nbsp; <b style="color:#526774">■ Nessun allarme</b></p>')
out.append(markdown2.markdown('## '+body,extras=['tables']).replace('<table>','<div class="scroll"><table>').replace('</table>','</table></div>'))
out.append('<h2>Dettaglio delle verifiche</h2>')
for m in areas:
    out.append('<details'+(' open' if m=='TR' else '')+'><summary>'+m+' · Segno, classificazione e stabilità</summary>')
    for g,title in [('cat','Catalogo'),('A2_dec','Decile A2')]:
        rows=[]
        for k,name in labels.items():
            v=pick(s,m,k,g)
            rows.append([name,dec(v.signAUC),dec(v.signBrier),dec(v.eventAUC),fmt(v.BA),fmt(v.negR),fmt(v.posR),fmt(v.signedRecall),fmt(v.signedPrecision)])
        out.append('<h3>'+title+'</h3>'+table(['Modello','AUC segno','Brier segno','AUC evento','BA3','Rich. −','Rich. +','Rich. con segno','Prec. con segno'],rows))
    out.append('<p>Per gli allarmi P9 con il segno P10 cambiano solo le decisioni. Le probabilità riportate sono quelle di P10.</p>')
    rows=[]
    for k in ['P9','P10']:
        z=pick(c,m,k)
        for tag,i in zip(['Ribasso','Centro','Rialzo'],'ncp'):
            rows.append([k+' · '+tag]+[num(z[i+j]) for j in 'ncp'])
    out.append('<h3>Esito reale per riga e previsto per colonna</h3>'+table(['Modello e realtà','Ribasso','Centro','Rialzo'],rows))
    rows=[]
    for y in ['2024','2025','2026','disjoint']:
        q=per[per.period==y];a,d=[pick(q,m,k) for k in ['P9','P10']]
        rows.append(['Date distanziate' if y=='disjoint' else y,num(d.months),dec(a.signAUC),dec(d.signAUC),dec(a.signBrier),dec(d.signBrier),fmt(a.signedRecall),fmt(d.signedRecall)])
    out.append('<h3>Stabilità temporale</h3>'+table(['Periodo','Mesi','AUC P9','AUC P10','Brier segno P9','Brier segno P10','Rich. P9','Rich. P10'],rows))
    out.append('<h3>Contrasti appaiati per mese</h3><p>Un valore positivo favorisce P10. Per ogni intervallo sono indicati gli estremi in unità decimali. L’ultima colonna include il controllo sulle omissioni annuali.</p>')
    rows=[]
    for k,tag in tags.items():
        z=b[(b.area==m)&(b.metric==k)].sort_values('L')
        rows.append([tag,dec(z.adv.iloc[0])]+[dec(x.lo)+' / '+dec(x.hi) for x in z.itertuples()]+['Sì' if z.passes.min() else 'No'])
    out.append(table(['Vantaggio','Stima','Blocchi di 3 mesi','Blocchi di 6 mesi','Superato'],rows)+'</details>')
out.append('</main></html>')
Path('Perseo_L04P10.html').write_text(''.join(out))
