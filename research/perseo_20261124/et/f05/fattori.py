"""F05B. Effetti marginali appaiati per tutte le combinazioni a parametri costanti."""
from pathlib import Path
src=Path(__file__).with_name('analisi.py').read_text()
exec(src[:src.index('a=read(')])
a=pd.concat([read('esiti'),read('coppie')],ignore_index=True)
a=a[(a.periodo=='lungo')&(~a.scenario.eq('c0'))&(~a.metodo.isin(['G','S']))]
assert len(a)==len(areas)*31*2*8*4 and not a.duplicated(['area','chiave']).any()
write(a.query("gruppo=='FULL'"),'tutte')
delta={'P':[('P','B'),('PR','R'),('PM','M'),('C','RM')],
       'R':[('R','B'),('PR','P'),('RM','M'),('C','PM')],
       'M':[('M','B'),('PM','P'),('RM','R'),('C','PR')]}
contrast=[(k,p,b) for k,d in delta.items() for p,b in d]
metrics=['CAGR','MaxDD','ordini','costi','fino2025','nel2026','Calmar','Sortino']
estimates=[];bande=[];results={};out=[]
for m in areas:
    with np.load(r/f'{m}_nav.npz') as prev,np.load(r/f'{m}_cn.npz') as new,np.load(r/f'{m}_sensnav.npz') as sens:
        np.testing.assert_array_equal(prev['days'],new['days'])
        mo=np.flatnonzero(~pd.DatetimeIndex(new['days']).to_period('M').duplicated())
        for s in a[a.area==m].itertuples():
            nav=(new if s.metodo in ['PR','PM','RM'] else prev)[s.chiave]
            assert abs(nav[-1]-s.finale)<1e-6
            if s.gruppo=='FULL' and s.metodo=='PR' and s.scenario=='c1':
                np.testing.assert_array_equal(nav,sens['lungo_'+s.ramo+'_soloPR_C'])
            results[m,s.gruppo,s.scenario,s.ramo,s.metodo]=np.diff(np.log(nav[mo]))*100
for sc in ['c1','c2','s1','s2']:
    cols=[];keys=[]
    for m in areas:
        for sig in ['H','BP']:
            tab=a[(a.area==m)&(a.scenario==sc)&(a.ramo==sig)].set_index(['metodo','gruppo']).sort_index()
            for k,p,b in contrast:
                e=tab.loc[p][metrics]-tab.loc[b][metrics]
                mat=e.drop('FULL')
                fields=dict(area=m,scenario=sc,ramo=sig,fattore=k,prova=p,contro=b)
                out.append(dict(**fields,**e.loc['FULL'],**{'med_'+n:t for n,t in mat.median().items()},migliori=(mat.CAGR>1e-8).sum(),meno_ordini=(mat.ordini<0).sum(),entrambe=((mat.CAGR>1e-8)&(mat.ordini<0)).sum()))
                for tv,groups in [('intero',['FULL']),('meta',mat.index)]:
                    avg=lambda tag:np.mean([results[m,g,sc,sig,tag] for g in groups],axis=0)
                    cols.append(avg(p)-avg(b))
                    keys.append(dict(**fields,universo=tv))
    x=np.stack(cols,axis=1)
    assert x.shape==(82,len(areas)*48)
    code=src[src.index("        for label,xx in"):src.index("write(meta,'meta')")]
    import textwrap
    exec(textwrap.dedent(code))
write(out,'effetti')
write(bande,'bande_fattori')
print(len(a),len(out),len(bande))
