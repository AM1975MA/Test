from freeze import *
labels={'UNICA':'UNICA','ORIG':'ORIG globale','I2':'ORIG nei 10 R','I20':'ORIG nei 20 R','I20half':'ORIG 20 · metà','I20skip':'ORIG 20 · astensione','C':'ET152C · intensità','Chalf':'ET152D · metà','Cskip':'ET152D · astensione','Sign':'Saldo direzionale'}
palette={'UNICA':'#087665','ORIG':'#2958a2','I20':'#824abb','C':'#c53f19'}
def pct(x):return ('%.2f%%'%x).replace('.',',')
def chart(v):
    x=v[list(palette)];x=x/x.iloc[0]*100
    hi=int(x.max().max()//50+1)*50;lo=int(x.min().min()//50)*50
    def y(z):return 210-194*(z-lo)/(hi-lo)
    s='<svg viewBox="0 0 850 245" role="img" aria-label="Capitale giornaliero indicizzato a 100">'
    for n in range(lo,hi+1,50):
        s+=f'<path d="M48 {y(n)}H835" stroke="#dce4ec"/><text x="4" y="{y(n)+4}">{n}</text>'
    for year in ['2024','2025','2026']:
        t=np.searchsorted(v.date,year);s+=f'<text x="{48+t*787/(len(v)-1)}" y="235">{year}</text>'
    for k,color in palette.items():
        pts=' '.join('%.1f,%.1f'%(48+i*787/(len(v)-1),y(z)) for i,z in enumerate(x[k]))
        s+=f'<polyline stroke="{color}" stroke-width="1.8" points="{pts}" fill="none"/>'
    return s+'</svg>'
s="""<!DOCTYPE html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>ET152 | Confronto operativo</title>
<style>body{max-width:980px;margin:auto;padding:3vw;background:#f3f6fa;color:#172f46;font:16px/1.48 system-ui}h1{font-size:clamp(28px,5vw,47px);line-height:1.1;margin:.3em 0}article{background:white;border-radius:12px;padding:2vw;margin:22px 0}small,a{color:#087665;font-weight:650}table{width:100%;border-collapse:collapse;font:14px system-ui;font-variant-numeric:tabular-nums}th,td{text-align:right;padding:8px}td:first-child,th:first-child{text-align:left;white-space:nowrap}thead{background:#19344b;color:white}tbody tr:nth-child(even){background:#eff4f9}section{overflow:auto}b,a{margin-right:16px}svg{width:100%;font:13px system-ui;fill:#52667c}p{max-width:85ch}@media print{article{break-inside:avoid}}</style>
<small>PERSEO / ET152 A–E / 18 DICEMBRE 2026</small><h1>ORIG e UNICA sullo stesso conto D2</h1>
<p>Da gennaio 2024 alla prima apertura di novembre 2026. UNICA ha la crescita maggiore e il calo massimo più contenuto in tutti e tre i panieri. Aggiungere il 25% di intensità prevista alla graduatoria ORIG peggiora entrambi rispetto a ORIG nei primi venti.</p>
<a href="#USA">USA</a><a href="#EU">Europa</a><a href="#TR">Trade Republic</a><a href="#bridge">Confronto con ET151</a>
<p>Ogni curva parte da 100. Il CAGR e il calo massimo usano il valore giornaliero all’apertura dopo i costi già sostenuti. Un falso è una scelta che non raggiunge +4% tra apertura del piano e quinta chiusura. Anche un piccolo guadagno rientra tra i falsi. Le ultime due colonne riportano le perdite e i ribassi di almeno il 4% fra le scelte valutabili.</p>"""
x=rd(Z/'result.csv');held=rd(Z/'false.csv').query("scope=='held'")
for m in ['USA','EU','TR']:
    s+=f'<article id="{m}"><h2>{m} · '+('USD' if m=='USA' else 'EUR')+'</h2>'+''.join(f'<b style="color:{c}">{labels[k]}</b>' for k,c in palette.items())+chart(rd(Z/('nav_'+m+'.csv')))
    for name,data in [('Pesi richiesti',x[x.m==m]),('Posizioni dopo gli ordini di apertura',held[held.m==m])]:
        v=data.set_index('rule').loc[list(labels)];f=pd.DataFrame(index=v.index)
        if 'cagr' in v:f['CAGR']=v.cagr.map(pct);f['Calo max']=v.dd.map(pct)
        f['Falsi / validi']=v.fp.astype(str)+' / '+v.valid.astype(str);f['Tasso']=(v.rate*100).map(pct);f['Mancanti']=v.total-v.valid;f['Perdite']=v.loss;f['≤ −4%']=v.severe
        f.index=f.index.map(labels);f.index.name='Regola'
        s+=f'<h3>{name}</h3><section>'+f.reset_index().to_html(index=False,border=0)+'</section>'
    s+='</article>'
b=rd(Z/'bridge.csv').set_index('m').iloc[:,2:].map(pct);b.columns=['Equiponderato 33','Pesi piano 33','D2 stessi 33','D2 intero 34'];b.index.name='Area'
s+='<article id="bridge"><h2>Dai CAGR di ET151 a quelli di ET152</h2><p>Primi due ORIG fra i dieci R. Le prime due colonne simulano il mantenimento fino al piano successivo senza costi. La seconda applica le quote del piano e lascia il residuo infruttifero. La terza comprende tutti gli eventi, costi e stop del motore D2 nelle stesse date. L’ultima estende il periodo alle aperture di inizio gennaio 2024 e inizio novembre 2026.</p><section>'+b.reset_index().to_html(index=False,border=0)+'</section></article>'
s+='<p>Metodo ET127 con stato dal 2020, ticket di una unità più 15 punti base per lato. Metà e astensione si applicano ai titoli fra i cinque più intensi dei venti con probabilità condizionata di rialzo sotto il 50%. Fonte interna Q corretta D2 e punteggi cumulativi ET151. Storico riutilizzato, disponibilità originaria e rettifiche da verificare. Nessun ordine reale.</p></html>'
Path('Perseo_ET152.html').write_text(s)
