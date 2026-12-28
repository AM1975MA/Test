"""Verifica W27 dalla radice. Ricalcola calendari e variabili senza importare il motore."""
from pathlib import Path
import numpy as np
import pandas as pd

KEY=['area','g','t','settore']
TOL=1e-10
ROOT=Path('W27/revisione')
GROUPS=['FULL']+[f'{j:02d}{p}' for j in range(1,16) for p in 'AB']
COLS=['m21','m63','vol','y','y5']
EXTRA=['m5','a5','a10']
MONTHS=pd.period_range('2021-10','2026-10',freq='M')
def build(area,cat):
    df=cat.loc[cat.market==area].reset_index(drop=True)
    # La partizione non separa repliche di una famiglia.
    assert df.groupby('family')[GROUPS[1:]+['settore']].nunique().to_numpy().max()==1
    assert (df[GROUPS[1::2]].to_numpy() ^ df[GROUPS[2::2]].to_numpy()).all()
    with np.load(f'D2/inputs/Perseo_F29/frozen/corrette/{area}.npz') as raw:
        d=pd.DatetimeIndex(raw['dates'])
        assert d.is_unique and d.is_monotonic_increasing and (d.dayofweek<5).all()
        assert np.array_equal(raw['names'],df.ticker)
        op,cl=raw['open'],raw['close']
    assert not (cl<=0).any() and not (op<=0).any()
    skip=df.indice.str.contains(r'^(?:msci|ftse) korea |gold miners|commodity producers gold')
    assert skip.sum()==(11 if area=='TR' else 0)
    ix=df.index[~skip & ~df.settore.isin(['','metalli_preziosi'])].to_numpy()
    meta=df.loc[ix,['settore','family',*GROUPS[1:]]].reset_index(drop=True)
    meta['FULL']=True
    op,cl=op[:,ix],cl[:,ix]
    loc=d.to_period('M')
    # Le candidature dipendono solo dalle chiusure che precedono il mese.
    def history(c):
        r=np.log(c[1:]/c[:-1])
        valid=np.isfinite(c[-1]) & (np.isfinite(r).sum(0)>=100)
        fields=pd.DataFrame({'m21':100*(c[-1]/c[-22]-1),'m63':100*(c[-1]/c[-64]-1),
                             'vol':100*pd.DataFrame(r[-21:]).std(ddof=1)})
        for k in (5,10):
            latest=100*(c[-1]/c[-1-k]-1)
            if k==5:
                fields['m5']=latest
            fields['a'+str(k)]=latest-100*(c[-1-k]/c[-1-2*k]-1)
        return valid,fields
    rows=[]
    for t,month in enumerate(MONTHS,-3):
        prior=np.flatnonzero(loc==month-1)
        u=prior[-1]
        entry=np.flatnonzero(loc==month)[1]
        e=(np.flatnonzero(loc==month+1)[1] if t<57 else d.get_loc('2026-11-02'))
        assert prior[0]<u==entry-2 and entry+5<e
        val,x=history(cl[u-126:u+1].copy())
        z=meta.join(x).loc[val].copy()
        for k,last in [('y',e),('y5',entry+5)]:
            z[k]=100*(op[last,val]/op[entry,val]-1)
        rows.append(z.assign(t=t,ultima=d[u].date().isoformat(),
                            taglio=d[prior[0]].date().isoformat(),apertura=d[entry].date().isoformat(),
                            fine=d[e].date().isoformat(),fine5=d[entry+5].date().isoformat()))
    a=pd.concat(rows,ignore_index=True)
    # Prima le linee, poi le famiglie. Aggregazioni indipendenti dalla presenza di esiti.
    dims=['t','settore','taglio','ultima','apertura','fine','fine5']
    fam=a.groupby(dims+['family'],as_index=False).agg(
        {**{k:'mean' for k in COLS+EXTRA},**{g:'first' for g in GROUPS}})
    for key in ['a5','m5']:
        fam['up'+key]=np.where(fam[key].isna(),np.nan,fam[key]>0)
    out=[]
    for g in GROUPS:
        z=fam.loc[fam[g]].groupby(dims)
        sc=z[COLS+EXTRA].mean()
        sc['cs']=z.m21.std(ddof=1)
        sc['ca']=z.upa5.mean().where(z.upa5.count()>=2)
        sc['c5']=z.upm5.mean().where(z.upm5.count()>=2)
        sc['n_fam']=z.size()
        sc['n_y']=z.y.count()
        sc['n_y5']=z.y5.count()
        out.append(sc.reset_index().assign(g=g,area=area))
    panel=pd.concat(out,ignore_index=True)
    bymonth=panel.set_index(['g','settore','t']).m21
    past=[]
    for i in [1,2,3]:
        locs=pd.MultiIndex.from_arrays([panel.g,panel.settore,panel.t-i])
        past.append(bymonth.reindex(locs).to_numpy())
    panel['mem']=np.mean(past,axis=0)
    panel['pos']=np.mean(np.asarray(past)>0,axis=0)
    panel.loc[panel.mem.isna(),'pos']=np.nan
    return panel.loc[panel.t>=0]

def validate(calc,ref,fields):
    assert calc.index.is_unique and ref.index.is_unique
    assert calc.index.equals(ref.index), (calc.index.difference(ref.index)[:1],ref.index.difference(calc.index)[:1])
    for c in fields:
        np.testing.assert_allclose(calc[c],ref[c],atol=TOL,rtol=0,equal_nan=True,err_msg=c)
        if c in ['m21','y','y5']:
            assert np.array_equal(np.sign(calc[c]),np.sign(ref[c]),equal_nan=True),c
    for c in ['ultima','taglio','apertura','fine','fine5']:
        if c in ref:
            assert calc[c].eq(ref[c]).all(),c
    print(len(ref),fields,'massimo scarto',float((calc[fields]-ref[fields]).abs().max().max()))

def main():
    cat=pd.read_csv('W25/privato/universo.csv',keep_default_na=False).merge(
        pd.read_csv('W19/privato/settori.csv',keep_default_na=False),how='left',
        on=['market','ticker','indice','gruppo17'],validate='one_to_one')
    assert cat.settore.notna().all() and cat.family.ne('').all()
    calc=pd.concat([build(m,cat) for m in ['TR','USA','EU']]).set_index(KEY).sort_index()
    old=pd.read_csv('W26/privato/settori.csv.gz').set_index(KEY).sort_index()
    validate(calc,old,COLS[:-1])
    assert (calc.n_fam==old.famiglie).all() and (calc.n_y==old.utili).all()
    print('cali W26C',len(calc[calc.m21<0]))
    new=pd.read_csv('W27/privato/pannello.csv.gz').set_index(KEY).sort_index()
    validate(calc,new,COLS+EXTRA+['ca','c5','cs','mem','pos'])
    for k,j in [('nf','n_fam'),('ny','n_y'),('ny5','n_y5')]:
        assert (new[k]==calc[j]).all(),k
    out=[]
    for (m,scope),z in calc.reset_index().groupby(['area',np.where(calc.index.get_level_values('g')=='FULL','intero','panieri')]):
        for phase,b in [('storia_2022_23',z[z.t<24]),('test_2024_26',z[z.t>=24])]:
            sub=b[b.m21<0]
            out.append(dict(area=m,insieme=scope,fase=phase,mesi_gruppo=b.groupby(['g','t']).ngroups,
                senza_calo=b.groupby(['g','t']).ngroups-sub.groupby(['g','t']).ngroups,
                settori_mese=len(b),m21_assente=b.m21.isna().sum(),cali=len(sub),
                unica_famiglia=(sub.n_fam==1).sum(),mese_mancante=sub.y.isna().sum(),cinque_mancante=sub.y5.isna().sum(),
                mese_parziale=((sub.n_y>0)&(sub.n_y<sub.n_fam)).sum(),cinque_parziale=((sub.n_y5>0)&(sub.n_y5<sub.n_fam)).sum(),
                mese_zero=sub.y.eq(0).sum(),cinque_zero=sub.y5.eq(0).sum(),
                mese_pos=sub.y.gt(0).sum(),cinque_pos=sub.y5.gt(0).sum()))
    result=pd.DataFrame(out)
    print(result.to_string(index=False))
    result.to_csv(ROOT/'dati.csv',index=False)
if __name__=='__main__':main()
