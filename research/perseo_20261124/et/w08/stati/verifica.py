from pathlib import Path
import pandas as pd,numpy as np
def read(p):return pd.read_csv(p,float_precision='round_trip')
def compare(l,r,key,cols):
 j=l.merge(r,how='outer',on=key,validate='1:1',indicator=True)
 assert (j._merge=='both').all(),j[j._merge!='both'].head()
 delta=np.asarray([(j[c+'_x']-j[c+'_y']).abs().fillna(0).to_numpy() for c in cols]).max(axis=0)
 return delta.max(),int((delta>1e-7).sum()),next(iter(j.loc[delta>1e-7,'date']),'')
a=read('u46_causale/results/U44_INTERO_NAV.csv')
b=read('u45_panieri/results/RAMI.csv')
c=read('ref/ORDINI_U44_STORIA.csv.gz')
s=[];z=[]
for m in ('TR','USA','EU'):
 r=read('priv/rami_'+m+'.csv');pd.testing.assert_frame_equal(r,b[b.market==m].reset_index(drop=True),atol=1e-12,rtol=0.)
 cv=read('priv/copertura_'+m+'.csv');assert (cv.loc[cv.score_usable,'signal']<cv.loc[cv.score_usable,'date']).all()
 for f in (15,30):
    k=m+str(f)+'.csv'
    h=read('priv/nav_'+k);e=read('priv/fit_'+k);o=read('priv/ordini_'+k);pairs=read('priv/coppie_'+k);v=read('priv/veto_'+k)
    assert (e.last_maturity<e.cutoff).all()
    err=compare(h,a.query('market==@m and bps==@f'),'date',['nav'])
    assert err[0]<1e-9
    sl=read('../u75/src/SLOT_'+m+'.csv.gz').query('role=="A" and bps==@f').reset_index(drop=True)
    pd.testing.assert_frame_equal(pairs,sl[['market','bps','date','old','other','donor_weight','other_weight']].set_axis(pairs.columns,axis=1),rtol=0.,atol=1e-10)
    keys=['date','ticker','kind'];cols=['signed_notional_eur','cost_eur']
    err2=compare(o,c[c.market==m],keys,cols) if f==15 else ('','','')
    s.append([m,f,len(r),r.day.nunique(),len(e),len(pairs),pairs.a.notna().sum(),len(v),len(h),err[0],h.err.max(),len(o),o.kind.eq('STOP').sum(),*err2])
    if not Path('tail/nav_'+k).exists():continue
    ht=read('tail/nav_'+k);ot=read('tail/ordini_'+k);pt=read('tail/coppie_'+k)
    p1=pt.query("date<'2026-07-01'");pd.testing.assert_frame_equal(p1,pairs)
    pre=compare(ht[ht.date<='2026-07-01'],h,'date',['nav'])
    if f!=15:continue
    daily=read('../u75/src/GIORNI_CODA_'+m+'.csv.gz')
    live=ht.query("'2026-07-01'<=date<='2026-11-02'").copy();live['nav_u44']=10000*live.nav
    tailerr=compare(live,daily[daily.date<='2026-11-02'],'date',['nav_u44'])
    ref=read('ref/ORDINI.csv').query("bps==15 and rule=='U44' and lag==0 and confirm==0 and slip==0") if m=='TR' else read('ref/ORDINI_U44_CODA_'+m+'.csv.gz')
    op=ot.query("'2026-07-01'<=date<'2026-11-02'")
    err3=compare(op,ref[ref.date<'2026-11-02'],keys,cols)
    z.append([m,pre[0],len(live),*tailerr,len(op),op.kind.eq('STOP').sum(),*err3])
def save(rows,cols,name):
 t=pd.DataFrame(rows,columns=cols.split());print(t.to_string(index=False));t.to_csv(name+'.csv',index=False)
save(s,'area pb rami stati fit date coppie veti aperture delta_nav errore_conto ordini stop delta_ordini scarti prima','storia')
save(z,'area delta_prefisso aperture delta_nav scarti_nav primo_nav ordini stop delta_ordini scarti primo','estensione')
assert len(s)==6 and len(z)==3
assert all(r[14]==0 for r in s if r[1]==15)
assert all(r[1]<1e-10 and r[4]==0 and r[9]==0 for r in z)
