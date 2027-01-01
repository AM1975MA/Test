from base import *
def prior(m):
    lab=pd.read_parquet(P/f'y_{m}.parquet')
    chosen=pd.read_parquet(P/f'scelte_{m}.parquet').query("regola=='V'")
    collected=[]
    for h in (5,21):
        u=lab[lab.h==h].copy()
        t=u.t.values;known=u.known.values
        group=np.where((u.src&1)>0,1,np.where((u.src&2)>0,2,4))*np.where(u.second21>0,1,-1)
        mon=(u.date.dt.year*12+u.date.dt.month).values
        assert not pd.DataFrame(dict(t=t,g=group)).duplicated().any()
        for c in 'cs':
            v=chosen[(chosen.h==h)&(chosen.costo==c)].copy()
            vv=u.reset_index(drop=True).reset_index().merge(v[['t','j','margin','tail_'+c]],on=['t','j'],validate='one_to_one').set_index('index')
            assert len(vv)==len(v)
            selected=np.isin(np.arange(len(u)),vv.index)
            obs=u[['d_'+c+'1','d_'+c+'2']].values-u[['loss_'+c+'1','loss_'+c+'2']].values
            for i,rec in vv.iterrows():
                i=int(i)
                for k,mask,minimum,span in [('D',selected,21,3),('L',group==group[i],63,6)]:
                    a=(known<t[i])&mask
                    n=a.sum();b=len(np.unique(mon[a]))
                    means=obs[a].mean(0) if n else np.array([np.nan]*2)
                    assert not n or (known[a].max()<t[i] and np.isfinite(means).all())
                    ok=bool(n>=minimum and b>=span and (means>0).all() and rec.margin>rec['tail_'+c])
                    collected.append(dict(area=m,t=int(rec.t),date=rec.date,h=h,j=int(rec.j),costo=c,regola=k,netto_stimato=rec.margin,rischio=rec['tail_'+c],
                        casi=n,mesi=b,passato_1=means[0],passato_2=means[1],accettato=ok,esito=rec['d_'+c]))
    z=pd.DataFrame(collected)
    z.to_parquet(P/f'conferma_{m}.parquet',index=False)
    z[z.accettato].drop(columns='esito').to_parquet(P/f'alt_scelte_{m}.parquet',index=False)
    return z
if __name__=='__main__':
    a=pd.concat([prior(m) for m in areas])
    r=[]
    for per in ('2022-24','2025-26'):
        lo,hi=periods[per];b=a[(a.date>=lo)&(a.date<hi)]
        for (m,h,c,k),g in b.groupby(['area','h','costo','regola']):
            z=g[g.accettato];e=z.esito.dropna()
            r.append(dict(area=m,H=h,costi=c,metodo=k,periodo=per,proposte=len(g),cambi=len(z),maturi=len(e),vincenti=(e>1e-8).sum(),esito_pb=e.mean()))
    save(r,'conferma')
