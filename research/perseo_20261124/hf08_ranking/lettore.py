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
def bar(head,k,n,color):
    return f'<div class="bars"><span>{head}<small>{int(k)} su {int(n)}</small></span><div class="bar"><i style="background:{color};width:{100*k/n:.3f}%"></i></div><b>{pct(k/n,1)}</b></div>'
def render():
    scores=table('classifiche',True).set_index(['market','date','position'])
    freq=table('errori').query('version=="base" and sample=="common"').set_index(['market','group'])
    prob=table('B_bande').query('version=="base" and block==6 and start=="2022-01" and metric=="su_altri"').set_index('market')
    funnel=table('B_passaggi').query('sample=="common"').set_index('market')
    acct=table('metriche').query('period=="main" and scenario=="base"').set_index(['market','arm'])
    b=table('B_metriche').query('period=="main" and scenario=="base"').set_index('market')
    compare=table('confronti').query('arm=="Insieme" and ref=="UNICA"').set_index('market')
    actual=table('base_decisioni_comuni',True).query('arm=="Insieme" and action!=0')
    omissions=table('omissioni',True).query('arm=="Insieme" and level=="decisione"')
    choices=actual.merge(omissions[['market','date','original','without']],on=['market','date'],validate='1:1')
    extra=table('B_omissioni').query('level=="decisione"').merge(table('B_proposte'),on=['market','date'],validate='1:1')
    notes={'USA':'Il vantaggio di 0,31 punti di CAGR si trasforma in una perdita di 0,07 punti con una seduta di ritardo. Le due regole comprano gli stessi due ETF nelle stesse date.',
      'EU':'La regola principale contiene il calo massimo di 2,02 punti ma rinuncia a 2,37 punti di CAGR. Anche il criterio più restrittivo perde terreno.',
      'TR':'La variante con avviso guadagna 1,09 punti di CAGR. Basta omettere il 3 maggio 2022 per scendere a −0,25 punti. In quella data ci sono lacune nelle chiusure precedenti.'}
    tags=[('UNICA','UNICA'),('Insieme','Qualità media'),('Vol','Solo volatilità'),('Stabilita','Solo stabilità'),('Sempre','Qualità senza fasce'),('Avviso','Avviso sul vicino')]
    pages=[]
    for m,title in [('USA','USA'),('EU','Europa'),('TR','Trade Republic')]:
        h=prob.loc[m];f=funnel.loc[m]
        near=freq.loc[m,'vicine'];alert=freq.loc[m,'secondo'];wide=freq.loc[m,'lontane']
        panel=f"""<section id="{m}"><h2>{title}</h2><h3>Quante volte l’ETF subito dietro supera il precedente?</h3>
        <p>Nei 51 mesi comuni, l’ordine si inverte nel {pct(near.rate,1)} dei confronti ravvicinati e nel {pct(wide.rate,1)} di quelli più distanti.</p>
        {bar('Vicini con avviso',alert.errors,alert.n,'#007366')}
        {bar('Altri vicini',near.errors-alert.errors,near.n-alert.n,'#7591a4')}
        <p class="meta">La tacca segna il 50%. Nei casi con avviso, il secondo è meno volatile e più stabile. Differenza fra i due gruppi <b>{delta(h.estimate)}</b>. Intervallo simultaneo esplorativo al 95% da {delta(h.lo)} a {delta(h.hi)}.</p>
        <div class="line"><span><span class="rate">{f.warning}</span><small>Avvisi</small></span><span><span class="rate">{f.held}</span><small>Su titolari</small></span><span><span class="rate">{f.possible}</span><small>Ammissibili</small></span><span><span class="rate">{f.buys}</span><small>Acquisti</small></span></div>
        <h3>Conto completo su 58 mesi</h3><p class="meta">In questa tabella compaiono anche i mesi esclusi dal confronto dei tre panieri. I cambi sono sostituzioni di un ETF del piano UNICA.</p>
        <table><thead><tr><th>Scelta</th><th>Cambi</th><th>CAGR</th><th>Calo max</th></tr></thead><tbody>"""
        for a,name in tags:
            row=b.loc[m] if a=='Avviso' else acct.loc[m,a]
            panel+=f'<tr class="{"bold" if a=="Insieme" else ""}"><td>{name}</td><td>{int(row.changes)}</td><td>{pct(row.cagr)}</td><td>{pct(-row.maxdd)}</td></tr>'
        panel+=f"""</tbody></table><p class="note">{notes[m]}</p>"""
        for category,t in [('Qualità media nelle fasce',choices),('Avviso sul vicino',extra)]:
            x=t[t.market.eq(m)].sort_values('date')
            panel+=f'<h3>{category} · {len(x)} cambi</h3><p class="meta">Apri una data per vedere i punteggi. A destra trovi il contributo al CAGR simulato di quel singolo cambio.</p>'
            for r in x.itertuples():
                i,j=(int(r.from_rank),int(r.to_rank)) if category.startswith('Qualità') else (int(r.old_position),int(r.position))
                old=scores.loc[m,r.date,i]
                new=scores.loc[m,r.date,j]
                gain=r.original-r.without
                change='Entrambi i criteri favoriscono il sostituto.' if new.Vol>old.Vol+1e-12 and new.Stabilita>old.Stabilita+1e-12 else 'Il sostituto è favorito dalla media dei due criteri.'
                holes=' Almeno una delle due serie ha chiusure mancanti nelle ultime 64 sedute.' if new.gaps+old.gaps else ''
                panel+=f"""<details><summary><span>{day(r.date)}<small>Dal {i}° al {j}° posto ORIG</small></span><strong class="{label(gain)}">{delta(gain)}</strong></summary>
                <div class="inner"><b>{change}</b><p>Il distacco corrisponde al {pct(abs(r.gap),1)} di quello tipico del mese.{holes}</p>
                <table><thead><tr><th>Caratteristica</th><th>Uscente</th><th>Entrante</th></tr></thead>
                <tbody><tr><td>Volatilità giornaliera</td><td>{pct(old.vol21)}</td><td>{pct(new.vol21)}</td></tr>
                <tr><td>Stabilità su 100</td><td>{number(old.Stabilita*100,1,False)}</td><td>{number(new.Stabilita*100,1,False)}</td></tr>
                <tr><td>Qualità media su 100</td><td>{number(old.Insieme*100,1,False)}</td><td>{number(new.Insieme*100,1,False)}</td></tr></tbody></table>
                <p>Scarto del CAGR rispetto a UNICA con tutti i cambi <b>{delta(r.original)}</b>. Omettendo soltanto questo cambio <b>{delta(r.without)}</b>.</p></div></details>"""
        pages.append(panel+'</section>')
    return Path('lettore.template').read_text().replace('<!--BODY-->',''.join(pages))
if __name__=='__main__':
    s=render()
    assert s.count('<details>')==32 and s.count('<section ')==3 and 'nan%' not in s
    Path('Perseo_HF08.html').write_text(s)
