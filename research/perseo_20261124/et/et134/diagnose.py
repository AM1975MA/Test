"""Accounting for membership vs order. No candidate promotion."""
from bridge import *
from measure134 import joined,disc,w,boot,models
import itertools,io,contextlib
def run():
    a=joined().merge(rd('et132/b/orders.csv.gz'),on='row',validate='1:1')
    a=a.merge(rd(B/'first10.csv'),how='left',on='row',validate='1:1')
    assert (a.I.notna()==(a.R<=10)).all()
    a['I']=a.I.fillna(a.R).astype(int)
    df=rd(O/'monthly.csv')
    meta=df.query("model=='R'").set_index(['market','month'])
    v=[];changes=[]
    for (m,t),g in a.groupby(key):
        if (m,t[:7]) not in meta.index:continue
        row=meta.loc[m,t[:7]]
        b=dict(market=m,month=t[:7],full=row.full,info=row['info'],late=row.late)
        h=g.nsmallest(10,'I')
        assert h.ORIG.is_monotonic_increasing and h.R.max()<=10
        if not h.valid.iloc[:2].all():continue
        first=h.iloc[:2]
        up=first.up.sum();dn=first.dn.sum()
        ideal=disc[:min(g.up.sum(),10)].sum()
        ndcg10=h.up.to_numpy()@disc/ideal if row.full and row['info'] else np.nan
        v.append(dict(**b,model='I',t2=(first.up.to_numpy(int)-first.dn.to_numpy(int))@w,up2=up,down2=dn,ndcg10=ndcg10))
        o=g.nsmallest(2,'ORIG')
        lost=o[o.R>10];add=first[~first.row.isin(o.row)]
        assert len(lost)==len(add) and ((o.ET90>20)<=(o.R>10)).all()
        assert set(first.row)==set(g[g.R<=10].nsmallest(2,'ORIG').row)
        changes.append(dict(**b,out10=len(lost),out20=(o.ET90>20).sum(),up_lost=lost.up.sum(),dn_lost=lost.dn.sum(),up_added=add.up.sum(),dn_added=add.dn.sum()))
    ks=['market','month']
    mov=pd.DataFrame(changes);save(mov,B/'changes.csv')
    z=pd.DataFrame(v);assert len(z[z.full])==meta.full.sum()
    keep=ks+['model','full','info','late','t2','up2','down2','ndcg10']
    data=pd.concat([df[keep].merge(z[ks],on=ks,validate='m:1'),z[keep]],ignore_index=True)
    save(z,B/'monthly_I.csv')
    tab=data.pivot(index=ks,columns='model',values='t2')
    mov=mov.set_index(ks).sort_index()
    assert not tab.isna().any().any()
    assert ((tab.ORIG-tab.I).abs()[mov.out10==0]<1e-14).all()
    test=data.month.ge('2024');main=test&data.full
    sels=dict(main=main,two=test,known=main&~data.late)
    for yr in ['2024','2025','2026']:sels[yr]=main&data.month.str.startswith(yr)
    out=[];parts=[]
    for name,use in sels.items():
        for (m,k),f in data[use].groupby(['market','model']):
            out.append(dict(market=m,sample=name,model=k,months=len(f),t2=f.t2.mean(),up2=f.up2.sum(),down2=f.down2.sum(),ndcg10=f.ndcg10.mean(),n10=f.ndcg10.count()))
        for m,g in data[use].groupby('market'):
            idx=g[g.model=='R'].set_index(ks).index
            t=tab.loc[idx];u=mov.loc[idx]
            for metric in ('up2','down2'):
                col='up' if metric=='up2' else 'dn'
                a1=g.pivot(index=ks,columns='model',values=metric)
                assert ((a1.ORIG-a1.I)==(u[col+'_lost']-u[col+'_added'])).all()
            assert np.allclose(t.ORIG-t.R,t.I-t.R+t.ORIG-t.I)
            parts.append(dict(market=m,sample=name,months=len(t),total=(t.ORIG-t.R).mean(),order=(t.I-t.R).mean(),access=(t.ORIG-t.I).mean(),months_out=(u.out10>0).sum(),**u[['out10','out20','up_lost','dn_lost','up_added','dn_added']].sum().to_dict()))
    save(out,B/'summary.csv');save(parts,B/'parts.csv')
    # Place the three diagnostic contrasts in their readable direction.
    methods=['ORIG','I','R','H','U','L07','ET90','VOL']
    work=data.rename(columns={'t2':'ndcg','down2':'down10','full':'main'})
    with contextlib.redirect_stdout(io.StringIO()):
        boot(work,list(itertools.combinations(methods,2)),B,1342)
    bands=rd(B/'bands.csv').rename(columns={'extra_down':'extra_down2'})
    assert len(bands)==252
    save(bands,B/'bands.csv')
    print(pd.DataFrame(parts).query("sample=='main'").round(5).to_string(index=False))
    print(pd.DataFrame(out).query("sample=='main' and model in ['ORIG','R','I']").round(5).to_string(index=False))
    print(bands.query('model in ["I","ORIG"] and ref in ["I","R"] and block==6').round(4).to_string(index=False))
if __name__=='__main__':run()
