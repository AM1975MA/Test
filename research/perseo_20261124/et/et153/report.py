from pathlib import Path
import pandas as pd,numpy as np
Z=Path("et153")
M=["USA","EU","TR"]
def rd(p):return pd.read_csv(p,float_precision="round_trip")
x=rd(Z/'comparison.csv');u=rd(Z/'scaled.csv');g=rd(Z/'alerts.csv');s=rd(Z/'scores.csv')
def fmt(a):return ('%.2f%%'%a).replace('.',',') if pd.notna(a) else '—'
def table(d):return '<section>'+d.to_html(index=False,border=0)+'</section>'
def plot(v):
    pal={'UNICA':'#086755','half':'#2462b2','veto':'#bb4430'}
    a=v[list(pal)]/v[list(pal)].iloc[0]*100
    hi=int(a.max().max()//50+1)*50;lo=int(a.min().min()//50)*50
    def y(z):return 210-194*(z-lo)/(hi-lo)
    s='<svg viewBox="0 0 850 245" role="img" aria-label="Capitale giornaliero indicizzato a 100">'
    for n in range(lo,hi+1,50):
        s+=f'<path d="M48 {y(n)}H835" stroke="#dce4ec"/><text x="4" y="{y(n)+4}">{n}</text>'
    for year in ['2024','2025','2026']:
        t=np.searchsorted(v.date,year);s+=f'<text x="{48+t*787/(len(v)-1)}" y="235">{year}</text>'
    for k,color in pal.items():
        pts=' '.join('%.1f,%.1f'%(48+i*787/(len(v)-1),y(z)) for i,z in enumerate(a[k]))
        s+=f'<polyline stroke="{color}" stroke-width="1.8" points="{pts}" fill="none"/>'
    return s+'</svg>'
body="""<!DOCTYPE html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>ET153 | Veto sulle scelte UNICA</title>
<style>body{max-width:970px;margin:auto;padding:3vw;background:#f3f6fa;color:#172f46;font:16px/1.48 system-ui}h1{font-size:clamp(28px,5vw,45px);line-height:1.1;margin:.3em 0}article{background:white;border-radius:12px;padding:2vw;margin:22px 0}small,a{color:#087665;font-weight:650}table{width:100%;border-collapse:collapse;font:14px system-ui;font-variant-numeric:tabular-nums}th,td{text-align:right;padding:8px}td:first-child,th:first-child{text-align:left;white-space:nowrap}thead{background:#19344b;color:white}tbody tr:nth-child(even){background:#eff4f9}section{overflow:auto}b,a{margin-right:16px}svg{width:100%;font:13px system-ui;fill:#52667c}p{max-width:85ch}@media print{article{break-before:page}}</style>
<small>PERSEO / ET153 A–E / 18 DICEMBRE 2026</small><h1>Quanto costa evitare una perdita?</h1>
<p>Il filtro segnala 24 posizioni. Sei avrebbero sottratto almeno l’1% al capitale nel conto UNICA, 17 hanno contribuito positivamente e una ha perso meno della soglia. Il CAGR scende in tutti i panieri. Solo il dimezzamento USA riduce sensibilmente il calo massimo.</p>
<a href="#USA">USA</a><a href="#EU">Europa</a><a href="#TR">Trade Republic</a>
<h2>Come leggere i risultati</h2><p>34 mesi da gennaio 2024 alla prima apertura di novembre 2026. Stessi due ETF di UNICA, esposizione ridotta su un solo titolo per piano fino al successivo evento nativo. 15 punti base per lato più una unità per ordine. NAV giornaliero di apertura. Dati storici già esaminati. Nessuna modifica operativa.</p>
<p>Ogni confronto casuale riassume 128 conti con identico numero di interventi e peso complessivo rimosso ai piani. Le medie sono ponderate a posteriori per uguagliare anche l’esposizione media giornaliera effettiva. UNICA scalata è una sensibilità matematica sui rendimenti giornalieri con liquidità a tasso zero, senza nuovi costi di ribilanciamento.</p>
<p>Falsi veto indica la percentuale di segnalazioni che non corrispondono a una perdita di almeno l’1% del capitale attribuita al titolo. Sotto +4% misura invece la quota delle scelte mantenute che non raggiunge il +4% dall’apertura del piano alla quinta chiusura, esclusi i dati mancanti. Il dimezzamento lascia invariato il conteggio dei titoli.</p>"""
for m in M:
    body+=f'<article id="{m}"><h2>{m} · '+('USD' if m=='USA' else 'EUR')+'</h2><b style="color:#086755">UNICA</b><b style="color:#2462b2">Metà</b><b style="color:#bb4430">Veto</b>'+plot(rd(Z/('nav_'+m+'.csv')))
    records=[]
    for rule,label in [('UNICA','UNICA'),('half','Metà'),('veto','Veto')]:
        for sample in ['observed','balanced']:
            if rule=='UNICA' and sample=='balanced':continue
            v=x[(x.m==m)&(x.rule==rule)&(x['sample']==sample)].iloc[0]
            records.append([label+(' casuale' if sample=='balanced' else ''),v.invested*100,v.cagr,v.dd,v.alarm_rate*100,v.rate*100])
        if rule!='UNICA':
            v=u[(u.m==m)&(u.rule==rule)].iloc[0];records.append(['UNICA scalata · '+label,v.invested*100,v.cagr,v.dd,np.nan,records[0][-1]])
    f=pd.DataFrame(records,columns=['Conto','Investito','CAGR','Calo max','Falsi veto','Sotto +4%'])
    for k in f.columns[1:]:f[k]=f[k].map(fmt)
    body+=table(f)
    h=s[(s.m==m)&(s.model=='full')].copy();h['horizon']=h.horizon.replace('economic','Perdita NAV')
    h=h.iloc[[3,0,1,2,4,5]] if list(h.horizon)==['10','21','42','5','63','Perdita NAV'] else h
    h=h[['horizon','valid','losses','auc','brier']];h.columns=['Sedute o obiettivo','Casi','Perdite','AUC','Brier']
    body+='<h3>Previsione delle perdite</h3><p>Agli orizzonti fissi la soglia è un ribasso di almeno il 4%. AUC 0,5 equivale al caso. Per il Brier è preferibile un valore basso.</p>'+table(h.round(3))
    v=g[g.m==m][['date','ticker','weight','full','threshold','contribution','loss']].copy()
    for k in v.columns[2:-1]:v[k]=(100*v[k]).map(fmt)
    v.loss=v.loss.map({1:'Sì',0:'No'});v.columns=['Piano','Titolo','Peso','Rischio stimato','Soglia','Contributo UNICA','Allarme corretto']
    body+='<h3>Tutte le posizioni segnalate</h3><p>Contributi calcolati nel conto originario fino alla decisione successiva, inclusi stop e costi attribuiti al titolo. Non sono rendimenti autonomi.</p>'+table(v)+'</article>'
Path('Perseo_ET153.html').write_text(body+'<p>Fonte interna Q D2, ET151 e UNICA. I campioni di veto sono piccoli, in particolare in EU e TR. I risultati richiedono dati nuovi per una conferma indipendente.</p></html>')
