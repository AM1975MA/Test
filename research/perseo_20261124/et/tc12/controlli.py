"""Verifiche esterne al motore e diagnostica delle previsioni TC12."""
from pathlib import Path
import numpy as np,pandas as pd
T=Path(__file__).parent;R=T/'out';P=T/'priv'
def rd(k):return pd.read_csv(R/(k+'.csv'))
def wr(t,k):pd.DataFrame(t).to_csv(R/(k+'.csv'),float_format='%.12g',index=False)
a=rd('conti');b=rd('estensione/conti');c=rd('modelli')
for f in [a,b,c]:
    assert f.errore.max()<1.e-6 and f.cassa_min.min()>=-1.e-6
assert (len(a),len(b),len(c))==(1152,280,180)
keys=['area','scenario','ingresso','rientro']
g=a.merge(b,on=keys);assert len(g)==184 and (g.sha_x==g.sha_y).all()
def cp(r):return 100*(np.prod(1+r/100)-1) if len(r) else np.nan
out=[]
for tab,f,idx in [('mesi',a,keys),('estensione/mesi',b,keys),('mesi_modelli',c,['area','scenario','metodo'])]:
    m=rd(tab);f=f.set_index(idx)
    assert len(m)==22*len(f) and not m.duplicated(idx+['mese']).any()
    assert m.groupby([x for x in idx if x!='scenario']+['mese']).durata.nunique().max()==1
    for i,y in m.groupby(idx):
        assert len(y)==22 and y.mese.is_monotonic_increasing
        q=f.loc[i];assert abs(q.saldo-y.saldo.iloc[-1])<1.e-5
        for cond,name in [(y.forte==0,'ord_pct'),(y.forte==1,'forti_pct'),(y.oltre5==1,'cinque_forti_pct')]:
            np.testing.assert_allclose(q[name],cp(y.loc[cond,'r_pct']),atol=1.e-6,equal_nan=True)
        for year in ['2025','2026']:
            t=y[y.mese.str.startswith(year)];p=t.forte==0
            out.append(dict(**dict(zip(idx,i)),fonte=tab,anno=year,n_ord=p.sum(),ordinari=cp(t.r_pct[p]),Z_ord=cp(t.Z_pct[p]),n_picchi=(~p).sum(),
                forti=cp(t.r_pct[~p]),Z_forti=cp(t.Z_pct[~p]),totale=cp(t.r_pct),Z=cp(t.Z_pct)))
wr(out,'anni')
u=rd('addestramento')
assert len(u)==22 and (u.ultima_ammessa<u.taglio).all()
v=rd('stime');w=rd('stime_z')
assert len(v)==len(w)==360
m=rd('mesi_modelli')
for h,j in [('V','ZV'),('D','ZD'),('V0','ZV0'),('V','Zsenza'),('V','Zgiorno')]:
    a1=m[m.metodo==h];a2=m[m.metodo==j]
    assert np.array_equal(a1.azione,a2.azione) and (a1.durata.values>=a2.durata.values).all()
for area in ['TR','USA','EU']:
    raw=pd.read_parquet(P/(area+'_origini.parquet'));z=raw[raw.train==1]
    assert raw.scarto_mese_TC11.abs().max()<1.e-7 and z.completo.min()==1
    assert (z.ammesso>z.fine).all()
    # Check same current features for each action across the three horizons.
    assert (raw.groupby(['train','h','azione'])[['peso','F','z21','amp','volZ','dF','dMom','dVol']].nunique()==1).all().all()
stats=[]
for area in ['TR','USA','EU']:
    for target,data,pred,real in [('V',v[v.durata==21],'p_valore','valore'),('D',v,'p_valore','valore'),('Z',w,'p_valore','attesa_valore'),('Z senza stato',w,'p_senza','attesa_valore')]:
        t=data[(data.area==area)&(data.mese<'2026-10')];x=t[pred].values;y=t[real].values
        if target in ('V','D'):assert (t.completo==1).all()
        stats.append(dict(area=area,stima=target,n=len(y),mesi=t.mese.nunique(),positivi=(x>0).sum(),corretti=((x>0)==(y>0)).sum(),
          mae_pb=np.mean(abs(x-y)),zero_pb=np.mean(abs(y)),media_se_si=np.mean(y[x>0]) if (x>0).any() else np.nan,
          media_se_no=np.mean(y[x<=0]) if (x<=0).any() else np.nan,correlazione=np.corrcoef(x,y)[0,1]))
wr(stats,'diagnosi')
tc=pd.concat([rd('tradingcalc'),rd('tradingcalc2')])
assert len(tc)==132 and tc.errore_max.max()<1.e-9
print('Incrocio',len(g),'duplicati controllati. Calcoli',len(tc)*4,'errore max',tc.errore_max.max())
