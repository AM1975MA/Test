"""Generate a self-contained HTML reader from the frozen anonymous tables."""
from pathlib import Path
import pandas as pd
def table(name,packed=False):
    return pd.read_csv('results/'+name+'.csv'+('.xz' if packed else ''),float_precision='round_trip')
def number(x,dec=2,sign=True):
    if abs(x)<.5*10**(-dec):x=0.
    return format(x,('+' if sign else '')+'.'+str(dec)+'f').replace('.',',').replace('-','−')
def pct(x,dec=2):return number(100*x,dec,False)+'%'
def delta(x):return number(100*x)+' pp'
def day(d):return pd.Timestamp(d).strftime('%d/%m/%Y')
def label(x):return 'pos' if x>=0 else 'neg'
def render():
    scores=table('indicatori',True).set_index(['market','date','position'])
    mset=table('B_appaiati').query('version=="base"').set_index('market')
    simple=table('B_sintesi').query('version=="base" and key=="G"').set_index('market')
    indiv=table('errori_singoli').query('version=="base" and sample=="common" and arm=="Estesa"').set_index(['market','target'])
    ac=table('metriche').query('period=="main" and scenario=="base"').set_index(['market','arm'])
    decision=table('base_decisioni_comuni',True)
    targets=decision.pivot(index=['market','date'],columns='arm',values='action')
    om=table('omissioni',True).query('level=="decisione"')
    events=decision[decision.action.gt(0)].merge(om[['market','arm','date','original','without']],on=['market','arm','date'],validate='1:1')
    pages=[]
    titles={'USA':'USA','EU':'Europa','TR':'Trade Republic'}
    notes={'USA':'La variante a intervalli di cinque sedute guadagna 5,94 punti di CAGR. Quattro dei sei cambi coincidono con la scelta basata sul solo rendimento a 63 sedute. Escludendo i tre mesi più favorevoli, il vantaggio scompare.',
        'EU':'Con guadagni passati simili, il titolo con crescita più regolare ha un leggero vantaggio medio. Nella selezione effettiva l’aggiunta alla regola precedente costa 2,79 punti di CAGR.',
        'TR':'La crescita stabile da sola guadagna 0,99 punti di CAGR. Omettendo il 3 maggio 2022 lo scarto diventa −0,34 punti. Il filtro supplementare sull’avviso lascia invariati i due cambi.'}
    names={'UNICA':'UNICA','Insieme':'Volatilità e percorso','Integrata':'Con crescita stabile','Crescita':'Solo crescita stabile','Momentum':'Solo rendimento a 63','Settimane':'Blocchi di 5 sedute','Avviso':'Avviso sul vicino','Conferma':'Avviso confermato'}
    for m,t in titles.items():
        p=mset.loc[m];q=simple.loc[m]
        panel=f"""<section id="{m}"><h2>{t}</h2><h3>Rendimento nelle 21 sedute successive</h3>
        <p>Nei 40 mesi comuni, i tre ETF con crescita più regolare avevano già guadagnato in media {number(100*q.diff_R63,2,False)} punti in più dei tre meno regolari nelle 63 sedute precedenti.</p>
        <div class="line"><span><span class="rate">{delta(q.diff_return21)}</span><small>Tra i tre più e i tre meno regolari</small></span><span><span class="rate">{delta(p.return21)}</span><small>Fra ETF con guadagni passati simili</small></span></div>
        <p class="meta">Il secondo confronto considera {int(p.n)} coppie distribuite su {int(p.months)} mesi. Sono due campioni differenti. La regolarità ha una relazione incerta con il rendimento successivo.</p>
        <h3>Quanto migliora la previsione</h3>
        <p>Riduzione relativa dell’errore dopo aver aggiunto l’indicatore a classifica, rendimenti passati, volatilità e stabilità del percorso. Un valore negativo indica un peggioramento.</p>
        <table><thead><tr><th>Obiettivo su 21 sedute</th><th>Riduzione</th></tr></thead><tbody>"""
        for k,title in [('future_G','Stabilità della crescita futura'),('positive3','Tre tratti positivi'),('return21','Rendimento')]:
            x=indiv.loc[(m,k),'reduction']
            panel+=f'<tr><td>{title}</td><td class="{label(x)}">{number(x*100)}%</td></tr>'
        panel+='</tbody></table><h3>Conto completo su 58 mesi</h3><div class="over"><table><thead><tr><th>Criterio</th><th>Cambi</th><th>CAGR</th><th>Calo max</th></tr></thead><tbody>'
        for a,name in names.items():
            r=ac.loc[m,a]
            panel+=f'<tr class="{"bold" if a=="Integrata" else ""}"><td>{name}</td><td>{int(r.changes)}</td><td>{pct(r.cagr)}</td><td>{pct(-r.maxdd)}</td></tr>'
        panel+=f"""</tbody></table></div><p class="note">{notes[m]}</p><p class="meta">Nella regola integrata i tre criteri hanno lo stesso peso. L’avviso riguarda solo il vicino subito dietro quando è meno volatile e più stabile. La conferma richiede anche una crescita più regolare.</p>"""
        for a,headline in [('Integrata','Regola integrata'),('Settimane','Blocchi di 5 sedute')]:
            g=events[(events.market==m)&(events.arm==a)].sort_values('date')
            panel+=f'<h3>{headline} · {len(g)} cambi</h3><p class="meta">Apri una data per confrontare i due ETF. A destra trovi il contributo al CAGR simulato di quel singolo cambio.</p>'
            for r in g.itertuples():
                i,j=int(r.from_rank),int(r.to_rank)
                old=scores.loc[m,r.date,i];new=scores.loc[m,r.date,j]
                impact=r.original-r.without
                desc='Il conto compra il sostituto.' if r.buy_on_day else 'Il conto cambia il piano senza comprare il sostituto quel giorno.'
                if r.action==targets.loc[(m,r.date),'Momentum']:desc+=' Anche il rendimento a 63 sedute porta allo stesso cambio.'
                if r.missing64:desc+=' Almeno una delle due serie ha chiusure mancanti nelle ultime 64 sedute.'
                score='G' if a=='Integrata' else 'G60'
                panel+=f"""<details><summary><span>{day(r.date)}<small>Dal {i}° al {j}° posto ORIG</small></span><strong class="{label(impact)}">{delta(impact)}</strong></summary>
                <div class="inner"><p>{desc}</p><table><thead><tr><th>Prima del piano</th><th>Uscente</th><th>Entrante</th></tr></thead><tbody>
                <tr><td>Rendimento a 63</td><td>{pct(old.R63)}</td><td>{pct(new.R63)}</td></tr>
                <tr><td>Tratti positivi a 63</td><td>{int(old.n63)}/9</td><td>{int(new.n63)}/9</td></tr>
                <tr><td>Stabilità della crescita su 100</td><td>{number(old[score]*100,1,False)}</td><td>{number(new[score]*100,1,False)}</td></tr>
                </tbody></table><p>Scarto del CAGR rispetto a UNICA con tutti i cambi <b>{delta(r.original)}</b>. Omettendo questo cambio <b>{delta(r.without)}</b>.</p></div></details>"""
        pages.append(panel+'</section>')
    common=Path('../hf08_ranking/lettore.template').read_text().split('<style>')[1].split('</style>')[0]
    return Path('lettore.template').read_text().replace('/*COMMON*/',common).replace('<!--PANELS-->',''.join(pages))
if __name__=='__main__':
    s=render()
    assert s.count('<details>')==43 and 'nan%' not in s
    Path('Perseo_HF09.html').write_text(s)
