from common import *
from tc02 import U
sys.path.insert(0,'data/fonte/x1')
from criteri import S
def choices(raw):
    a=raw[raw.alto&np.isfinite(raw[['freq','mom','beta','vol','anno']]).all(axis=1)].copy()
    a=a[a.groupby('data').j.transform('size')>=3].sort_values(['data','j'])
    for k,j in [('C','freq'),('M','mom')]:
        a[k]=a.groupby('data')[j].rank(ascending=False,method='first')
    return a
def simulate(e,t,j,scenario):
    lag,frac,bp,_=S[scenario];f=bp/1e4
    a=t+lag;b=a+21
    def cap(s):
        return np.maximum(0,np.floor(frac*np.nan_to_num(np.minimum(e['med'][s,j],e['vol'][s,j]))))
    op=e['op'];ok=e['ok'];cash=e['div'].cumsum(0)
    px=op[a,j];lim=e['pc'][a,j]*1.02
    size=np.floor(9999/np.where(lim>0,lim*(1+f),np.inf))
    qty=np.where(ok[a,j]&(px<=lim),np.minimum(size,cap(a)),0)
    rem=qty.copy();pnl=-qty*np.where(qty>0,px,0)*(1+f)-(qty>0).astype(float)
    assert np.min(pnl)>=-1e4-1e-8
    for i in range(5):
        h=b+i
        pnl+=rem*((cash[h,j]-cash[a,j]) if i==0 else e['div'][h,j])
        sale=np.where(ok[h,j],np.minimum(rem,cap(h)),0)
        pnl+=sale*np.where(sale>0,op[h,j],0)*(1-f)-(sale>0).astype(float)
        rem-=sale
        if not i:first=rem.copy()
    mark=np.where(rem>0,op[b+4,j],0)*rem
    assert np.isfinite(mark+pnl).all() and (rem>=0).all()
    return pd.DataFrame(dict(pb=pnl+mark,zero=pnl,miss=qty==0,slow=first>0,left=rem>0,mark=mark,qty=qty))
def run():
    rows=[];unc=[];ph=[];checks=[];rawout=[]
    for m in areas:
        with np.load(f'data/sim8/{m}_mercato.npz') as z:e={k:z[k] for k in ('days','op','pc','ok','vol','med','div')}
        cal=pd.DatetimeIndex(e['days']);idx=pd.read_parquet(U/f'{m}_giorni_b.parquet').index
        u=pd.read_parquet(U/f'{m}_21_b.parquet',columns=['data','j','alto','freq','mom','beta','vol'])
        s=pd.read_parquet(U/f'{m}_21.parquet',columns=['data','j','anno','alto','stima','adv'])
        assert s[['data','j','alto']].equals(u[['data','j','alto']]) and s.adv.min()>=1.e6
        u['anno']=s.anno
        u=u[(u.data>='2024-04-02')&(u.data<=cal[-28])]
        a=choices(u)
        for t in a.data.unique()[[0,len(a.data.unique())//2,-2]]:
            pd.testing.assert_frame_equal(choices(u[u.data<=t]),a[a.data<=t])
        orig=pd.read_parquet(P/'tc07.parquet').query("area==@m and data>='2024-04-02'").set_index('data')
        orig=orig.loc[orig.index<=cal[-28]]
        j=a.j.to_numpy();t=cal.get_indexer(a.data)
        assert t.min()>=0 and np.all(t+27<len(cal))
        ix=pd.DatetimeIndex(a.data.unique())
        assert orig.index.isin(ix).all() and ix.isin(idx).all()
        add=~ix.isin(orig.index)
        checks.append(dict(area=m,inizio=ix[0],fine=ix[-1],date=len(ix),recuperate=add.sum(),titoli=len(a),
           cambi_spareggio_C=(a[a.C==1].set_index('data').j.loc[orig.index]!=orig.j).sum(),
           cambi_spareggio_M=(a[a.M==1].set_index('data').j.loc[orig.index]!=orig.jm).sum()))
        alltest={}
        for sc in S:
            v=simulate(e,t,j,sc);v.index=a.index
            v=pd.concat([a[['data','j','C','M']],v],axis=1);v['area']=m;v['scenario']=sc;rawout.append(v)
            c=v[v.C==1].set_index('data');mm=v[v.M==1].set_index('data')
            g=v.groupby('data').pb.mean()
            assert c.index.equals(mm.index) and c.index.equals(g.index)
            c3=v[v.C<=3].groupby('data').pb.mean();m3=v[v.M<=3].groupby('data').pb.mean()
            tests={'C_G':c.pb-g,'M_G':mm.pb-g,'C_M':c.pb-mm.pb,'C3_M3':c3-m3,'C3_G':c3-g,'M3_G':m3-g}
            phase=idx.get_indexer(ix)%21
            for name,d in tests.items():
                alltest[(sc,name)]=d
                for off,x in d.groupby(phase):ph.append([m,sc,name,off,len(x),x.mean(),(x>0).mean()])
            delta=tests['C_M']
            rows.append(dict(area=m,scenario=sc,N=len(ix),C=c.pb.mean(),M=mm.pb.mean(),G=g.mean(),
                       **{k:x.mean() for k,x in tests.items()},C_M_med=delta.median(),successo=(delta>0).mean(),
                       C_M_azzerato=(c.zero-mm.zero).mean(),C_M_originali=delta[~add].mean(),C_M_aggiunte=delta[add].mean(),
                       C_mancati=c.miss.sum(),M_mancati=mm.miss.sum(),C_lenti=c.slow.sum(),M_lenti=mm.slow.sum(),
                       C_residui=c.left.sum(),M_residui=mm.left.sum(),C_M_fasi=(delta.groupby(phase).mean()>0).sum(),
                       C_G_fasi=(tests['C_G'].groupby(phase).mean()>0).sum(),C3_G_fasi=(tests['C3_G'].groupby(phase).mean()>0).sum()))
        data=pd.DataFrame(alltest).reindex(cal[(cal>=ix.min())&(cal<=ix.max())])
        for l in [42,126]:
            for (sc,metric),mu,lo,hi,pv,n in zip(alltest,*bands(data,l)):
                unc.append([m,sc,l,metric,mu,lo,hi,pv,n])
    pd.concat(rawout,ignore_index=True).to_parquet(P/'tc08.parquet',index=False)
    write(rows,'tc08');write(checks,'tc08_date')
    write(pd.DataFrame(ph,columns='area scenario misura fase n media successo'.split()),'tc08_fasi')
    write(pd.DataFrame(unc,columns='area scenario blocco misura media inf sup p_max rep'.split()),'tc08_bande')
    print(pd.DataFrame(checks).to_string(index=False))
    print(pd.DataFrame(rows).round(2).to_string(index=False))
if __name__=='__main__':run()
