from daily import *
from html import escape
import markdown2
def read(n):return pd.read_csv('p9/'+n+'.csv')
s=read('summary');a=read('audit');conf=read('confusion');bands=read('bands')
def fmt(x,n=1,mul=100,suffix='%'):
    if not np.isfinite(x):return '—'
    return f'{x*mul:,.{n}f}'.replace(',','@').replace('.',',').replace('@','.')+suffix
def num(x):return fmt(x,0,1,'')
def dec(x):return fmt(x,4,1,'')
def tbl(header,rows):
    return '<div class="scroll"><table><thead><tr>'+''.join('<th>'+v+'</th>' for v in header)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+str(c)+'</td>' for c in row)+'</tr>' for row in rows)+'</tbody></table></div>'
def pick(df,m,k='G',g='cat'):return df[(df.area==m)&(df.scope==g)&(df.model==k)].iloc[0]
labels={'G':'Attenzione','D':'Solo ETF','U':'Media altri','P':'Etichette mescolate','Init':'Pesi iniziali','Freq':'Frequenze','S147':'Seme 147','S347':'Seme 347','G_raw':'G senza calibrazione'}
style="""*{box-sizing:border-box}body{margin:0;color:#153245;background:#eff3f4;font:16px/1.53 system-ui,sans-serif}main{max-width:1000px;background:white;padding:clamp(16px,5vw,54px);margin:auto}header{font-weight:bold;font-size:12px;letter-spacing:1.6px;color:#086558;border-bottom:1px solid #b9d1cf;padding-bottom:14px}h1{font-size:clamp(29px,4vw,47px);line-height:1.1;letter-spacing:-.03em}h2{font-size:24px;line-height:1.23;margin-top:1.7em;border-top:1px solid #bbcdcf;padding-top:20px}h3{font-size:18px;margin:1.4em 0 .4em}a{color:#006952}.scroll{overflow-x:auto;margin:14px 0 18px}table{border-collapse:collapse;font-variant-numeric:tabular-nums;width:100%;font-size:14px}th,td{text-align:right;border-bottom:1px solid #dce5e8;padding:8px}td{white-space:nowrap}th{font-weight:600;background:#173447;color:white}th:first-child,td:first-child{text-align:left}tbody tr:nth-child(even){background:#f1f5f6}details{margin:18px 0;border:1px solid #c8d7dc;padding:0 16px 12px;border-radius:8px}summary{cursor:pointer;font-size:19px;color:#065e58;font-weight:650;padding:13px 0}article{display:flex;gap:12px;flex-wrap:wrap}section{flex:1;min-width:205px;background:#f2f6f7;padding:15px}section b{font-size:17px}section small{color:#445a68}section div{margin-top:5px;font-size:14px}section strong{float:right}i{display:block;background:#dfe6e9;height:9px;margin:4px 0 8px}em{display:block;height:100%}li{margin:8px 0}code{overflow-wrap:anywhere}p{max-width:84ch} @media print{body{font-size:10pt}main{padding:0}th{color:#122e40}section,table,tr{break-inside:avoid}h2,h3{break-after:avoid}}"""
md=Path('p9/README.md').read_text();top,body=md.split('## ',1)
out=['<!DOCTYPE html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Perseo · L04P9</title><style>'+style+'</style><main><header>PERSEO ETF &nbsp; / &nbsp; L04P9 &nbsp; / &nbsp; 24 DIC 2026</header>',markdown2.markdown(top),'<h3>Estremi riconosciuti con il segno corretto</h3><article>']
for m in areas:
    v=pick(s,m)
    out.append(f'<section><b>{m}</b><br><small>{num(v.n)} esiti valutabili</small>')
    for tag,h,c in [('Ribassi',v.negR,'#b24a2d'),('Rialzi',v.posR,'#047668')]:
        out.append(f'<div>{tag}<strong>{fmt(h)}</strong></div><i><em style="background:{c};width:{h*100:.3f}%"></em></i>')
    out.append('</section>')
out.append('</article><p>Le barre indicano il richiamo per classe sul catalogo, da 0 a 100%. Ogni data pesa uno.</p>')
for m in areas:
    out.append('<details'+(' open' if m=='TR' else '')+'><summary>'+m+' · Classi, errori e confronti</summary>')
    c=pick(conf,m)
    out.append('<h3>Evento reale per riga e previsto per colonna</h3>')
    out.append(tbl(['Realtà','Ribasso','Centrale','Rialzo','Totale'],[[lab,num(c[i+'n']),num(c[i+'c']),num(c[i+'p']),num(sum(c[i+h] for h in 'ncp'))] for i,lab in zip('ncp',['Ribasso','Centrale','Rialzo'])]))
    out.append('<p>Conteggi grezzi. Le percentuali nelle altre tabelle sono ponderate per data.</p>')
    for g,title in [('cat','Catalogo completo'),('A2_dec','Decile A2')]:
        table=[]
        for k in ['G','D','U','P','Init','Freq','S147','S347']:
            v=pick(s,m,k,g);ax=pick(a,m,k,g)
            table.append([labels[k],fmt(v.BA,2),fmt(v.negR),fmt(v.posR),fmt(v.negP),fmt(v.posP),dec(v.Brier),dec(ax.eventAUC),dec(ax.signAUC)])
        out.append('<h3>'+title+'</h3>'+tbl(['Modello','BA3','Rich. −','Rich. +','Prec. −','Prec. +','Brier','AUC evento','AUC segno'],table))
    out.append('<h3>Controlli statistici sul catalogo</h3>')
    b=bands[(bands.area==m)&(bands.scope=='cat')]
    trans=['BA3 sopra ⅓','Brier contro frequenza','Richiamo − sopra ⅓','Richiamo + sopra ⅓','Precisione − sopra prevalenza','Precisione + sopra prevalenza','Brier contro inizializzazione','Brier contro permutazione','BA3 contro dati propri','Brier contro dati propri','BA3 contro media','Brier contro media']
    table=[]
    for tag,(k,d) in zip(trans,b.groupby('metric',sort=False)):
        q=d[d.L==6].iloc[0];table.append([tag,dec(q.estimate),dec(q.lo),dec(q.hi),'Sì' if d.passes.min() else 'No'])
    out.append(tbl(['Differenza favorevole se positiva','Stima','Limite inf.','Limite sup.','Superato'],table))
    out.append('<p>Intervalli simultanei con blocchi di sei mesi. Per superare il controllo servono anche il risultato a tre mesi e le omissioni annuali. Le differenze sono in unità decimali.</p></details>')
out.append(markdown2.markdown('## '+body,extras=['tables']).replace('<table>','<div class="scroll"><table>').replace('</table>','</table></div>'))
out.append('</main></html>')
Path('Perseo_L04P9.html').write_text(''.join(out))
