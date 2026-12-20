"""Ricostruzione delle stime e delle decisioni. Nessun input sui rendimenti realizzati di confronto."""
from shared import *
def main():
    for path in ['inputs','audit-inputs','frozen','balance']:check('et174/'+path+'.sha256')
    a=pd.concat([rd(s,usecols=KEY+['ok','f7','p','down','sign']) for s in sorted(Path('et119/out').glob('forecast_*.gz'))])
    a=a[a.ok & (a.date>='2024-01')].copy()
    assert a.date.max()<'2026-11' and len(a)==55088 and not a.duplicated(KEY).any()
    ref=rd('et174/forecasts.csv.gz')
    a=a.merge(ref.drop(columns=['sign','f7']),on=KEY,validate='1:1')
    pd.testing.assert_frame_equal(a[KEY+['sign','f7']],ref[KEY+['sign','f7']],check_exact=True)
    s=rd('et174/training.csv').set_index(['m','cut'])
    d=rd('et130/lock/residui.csv').set_index(['market','cut'])
    h=rd('et174/plans.csv').set_index(['m','date'])
    b=rd('et174/balance_plan.csv').set_index(['m','date'])
    p=[];summary=[]
    for (m,dt),g in a.groupby(['market','date'],sort=False):
        cut=pd.Period(dt,freq='Q').start_time.strftime('%Y-%m-%d')
        t=s.loc[m,cut];u=h.loc[m,dt];v=b.loc[m,dt]
        assert t.last_a<cut<=dt and t.last_param<cut and u.known<dt
        z=g.p.to_numpy()+g.down.to_numpy()
        y,j=calibrated(z,t.weight,d.loc[m,cut].to_numpy())
        assert np.allclose(z*g.sign,g.p,atol=1.e-12,rtol=0.)
        err=np.abs(g[['A0','A1','A2']].values-np.column_stack([z,y,j])).max()
        assert err<1.e-13 and g.f7.sum()==2 and np.isfinite(g.S1).all()
        pair=g[g.f7].set_index('ticker').loc[[u.fav,u.mate]]
        assert (u.fav,u.mate)==(v.fav,v.mate)
        masks={}
        for i in [0,1,2]:
            risk=pair['A'+str(i)]*(1-pair.sign)*pair.S1
            gap=float(risk.iloc[0]-risk.iloc[1]);flag=int(gap>.003)
            assert abs(gap-u['g'+str(i)+'1'])<1.e-13 and flag==u['x'+str(i)+'1']
            masks['H'+str(i)+'1']=flag
        old,new=masks['H11'],masks['H21']
        masks.update(K=old*new,N=(1-old)*new,R=old*(1-new))
        assert old==masks['K']+masks['R'] and new==masks['K']+masks['N']
        for k in [1,2]:
            flag=int(-v['spread'+str(k)]>.003)
            assert flag==v['conflict'+str(k)]
            masks['M'+str(k)]=flag
        p.append(dict(m=m,date=dt,known=u.known,a=u.a,b=u.b,fav=u.fav,mate=u.mate,w_fav=u.w_fav,**masks))
        summary.append(dict(m=m,date=dt,cut=cut,last=t.last_a,n=len(g),f7=g.f7.sum(),weight=t.weight,err=err,
                 sample='storico_ET174'))
    assert len(p)==102 and len(a)==len(ref)
    save(p,'decisions.csv');save(summary,'reproduction.csv')
    print(len(a),'previsioni storiche su',len(p),'piani riprodotte')
if __name__=='__main__':main()
