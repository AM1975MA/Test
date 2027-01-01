from study import *
def extension():
    verify()
    bench=[];phase=[];contrast=[];impact=[];splitstate=[]
    for m in ['USA','TR','EU']:
        ds=[];labs=[]
        for h in [5,21]:
            p=load(m,h)
            dt=p['dates'];yr=dt.year.to_numpy();r=pd.read_parquet(PR/f'date_{m}_{h}.parquet')
            old=pd.read_parquet(ROOT.parent/'prev'/'privati6'/f'{m}_giorni_b.parquet')[h]
            w=p['w'];x=p['x'];y=p['y'];z=stdrank(y,w)
            a=r.partecipazione.to_numpy();f=old.continuita.to_numpy();m0=old.aggiornato.to_numpy()
            eq=dot(stdrank(x[:,:,0]+x[:,:,3],w),z,w.sum(1))
            same=np.isfinite(f+m0+a)
            eq=np.where(same,np.nan_to_num(eq),np.nan)
            sw=np.where(same,np.where(a==1,f,m0),np.nan)
            dif={'su_freq':sw-f,'su_mom':sw-m0,'su_media':sw-eq}
            for k,g in [('freq',f),('mom',m0),('diretto',f-m0)]+list(dif.items()):
                if k in dif:v=g;u=np.where(np.isfinite(v),0.,np.nan)
                else:v=np.where(a==1,g,np.nan);u=np.where(a==0,g,np.nan)
                n1,n0=np.isfinite(v).sum(),np.isfinite(u).sum()
                if min(n1,n0)>=126:
                    labs.append(dict(H=h,misura=k,n1=n1,n0=n0));ds.extend([v,u])
            periods={'totale':yr>0,'fino2019':yr<=2019,'2020-21':(yr>=2020)&(yr<=2021),
                     '2022-24':(yr>=2022)&(yr<=2024),'2025-26':yr>=2025}
            for k,b in periods.items():
                ix=b&same
                if ix.sum()==0:continue
                bench.append(dict(area=m,H=h,periodo=k,n=ix.sum(),freq=f[ix].mean(),mom=m0[ix].mean(),
                     media=eq[ix].mean(),scelta=sw[ix].mean(),**{key:v[ix].mean() for key,v in dif.items()}))
                for level in [0,1]:
                    g=ix&(a==level)
                    if g.any():splitstate.append(dict(area=m,H=h,periodo=k,partecipazione=level,n=g.sum(),
                        freq=f[g].mean(),mom=m0[g].mean(),gap=(f[g]-m0[g]).mean()))
            for i in range(h):
                ix=(np.arange(len(dt))%h==i)&same
                phase.append(dict(area=m,H=h,fase=i,n=ix.sum(),**{k:v[ix].mean() for k,v in dif.items()}))
            if m=='USA' and h==5:
                pr=pd.read_parquet(PR/'pred_USA_5.parquet')
                best={k:pr.loc[pr.groupby('data')[k].idxmax()].set_index('data').j.reindex(dt) for k in 'ABC'}
                for k,ix in split(yr).items():
                    for alt in 'BC':
                        g=r[ix&r.BA.notna()]
                        u=g['top'+alt]-g.topA
                        changes=best[alt][g.index]!=best['A'][g.index]
                        assert np.all(u[~changes]==0)
                        b=u.groupby(g.fase).mean()
                        key=u.abs().idxmax()
                        month=u.groupby(g.index.to_period('M')).sum().abs().idxmax()
                        impact.append(dict(periodo=k,test=alt+'A',date=len(g),cambi=changes.sum(),
                            media_pb=1e4*u.mean(),mediana_cambi_pb=1e4*u[changes].median(),
                            min_fase_pb=b.min()*1e4,max_fase_pb=b.max()*1e4,
                            estremo=key.date(),delta_estremo_pb=u[key]*1e4,
                            senza_data_pb=u.drop(key).mean()*1e4,mese=month,senza_mese_pb=u[g.index.to_period('M')!=month].mean()*1e4,
                            min_rendimento=min(g['top'+alt].min(),g.topA.min()),max_rendimento=max(g['top'+alt].max(),g.topA.max())))
                        assert np.isfinite(u).all() and (g[['top'+alt,'topA']].min()>-1).all()
        band(m,ds,labs,contrast)
    for data,k in [(bench,'scelta'),(splitstate,'attribuzione'),(impact,'primo'),(phase,'fasi_E'),(contrast,'bande_E')]:
        save(data,k)
if __name__=='__main__':extension()
