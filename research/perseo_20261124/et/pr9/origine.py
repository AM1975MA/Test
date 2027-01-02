"""Ricalcolo TR a partire da componenti W07/W06 e nastro U87 congelato."""
from pathlib import Path
import numpy as np,pandas as pd,os,sys,hashlib,warnings,inspect
from functools import lru_cache
R=Path(__file__).resolve().parents[1];T=R/'tmp9';P=R/'priv9';O=R/'pr9/out'
os.chdir(T)
sys.path.insert(0,str(R/'pr8'));from temi import labels,eventi,ids,campo
sys.path.insert(0,str(T/'et208/storia'))
import donatore as d
d.D=T;d.F=T/'code/Perseo_F29/frozen';d.P=d.F/'project'
import ricostruisci as rr
warnings.filterwarnings('ignore',category=RuntimeWarning)
warnings.filterwarnings('ignore',category=FutureWarning)
end=pd.Timestamp('2026-11-02')
def save(rows,k,priv=False):
    pd.DataFrame(rows).to_csv((P if priv else O)/(k+'.csv'),index=False,float_format='%.13g')
def same(a,b):
    return (a[['a','b']].fillna('').values==b[['a','b']].fillna('').values).all(1)
def match(a,b):
    return (np.sort(a[['a','b']].fillna('').to_numpy(),1)==np.sort(b[['a','b']].fillna('').to_numpy(),1)).all(1)
def valid():
    for line in Path('et208/storia/fonti.sha256').read_text().splitlines():
        h,f=line.split('  ')
        if Path(f).parent==Path('workhist') and f.split('/')[-1].startswith(('GIORNI','CANDIDATI','SEGNALI')):
            assert hashlib.sha256(Path(Path(f).name).read_bytes()).hexdigest()==h
def regrade():
    src=Path('f03/dati/replica_u76.py').read_text().split('rows=[]')[0]
    v={'sys':sys};argv=sys.argv;sys.argv=['score',str(P)]
    exec(src,v);sys.argv=argv;v['A']=d.F
    sc=v['score']('TR');q=v['load_t']('TR')
    rows=[];names=pd.Index(np.load(d.F/'corrette/TR.npz')['names']);allq=[]
    for date,g in q.groupby('date'):
        stamp=sc.index[sc.index<date][-1]
        assert g.score_date.eq(stamp).all()
        t=g.copy();score=t.ticker.map(sc.loc[stamp]);rank=score.where(t.eligible_alt).rank(ascending=False,method='max')
        np.testing.assert_allclose(rank,t['rank'],atol=0,rtol=0,equal_nan=True)
        t['score']=score;t['rank']=rank
        allq.append(t[['date','ticker','score','rank','eligible','known','score_date']])
        rows.append(dict(data=date,stima=stamp,candidati=len(t),letti=(rank.notna()&t.ticker.isin(names)).sum(),diversi=0))
    a=pd.concat(allq);b=pd.concat([pd.read_csv(x) for x in sorted(T.glob('CANDIDATI_20*.csv.gz'))]).query("date<'2026-11-02'")
    x=a.merge(b,on=['date','ticker'],suffixes=('','_ref'),validate='1:1');assert len(x)==len(a)==len(b)
    np.testing.assert_array_equal(x['rank'],x.rank_ref)
    assert (x.known==x.known_ref).all() and (x.score_date==x.score_date_ref).all()
    err=(x.score-x.score_ref).abs().max()
    print('ranghi',len(a),sum(t['letti'] for t in rows),'scarto punteggi',err)
    save(rows,'ranghi');a.to_csv(P/'ranghi.csv.gz',index=False,compression={'method':'gzip','mtime':0})
    return a
def readplan():
    p=pd.read_csv('privato/piani_ricalibrati.csv',parse_dates=['date','known']).query("market=='TR' and date<@end").reset_index(drop=True)
    ref=pd.read_csv('et12/dati/piani.csv',parse_dates=['date','known']).query("market=='TR' and date<@end").reset_index(drop=True)
    w=pd.read_csv(d.F/'plans/TR_F7.csv',parse_dates=['date','known']).query('date<@end').reset_index(drop=True)
    for z in [ref,w]:pd.testing.assert_frame_equal(p[['date','known','a','b']],z[['date','known','a','b']],check_dtype=False)
    assert (p.known<p.date).all() and (p.changed==~same(p,p[['origin_a','origin_b']].rename(columns={'origin_a':'a','origin_b':'b'}))).all()
    return p
def port():
    t=d.get();book,cal=d.plans()
    q=pd.read_csv('W08/u75/segnali.csv.gz',parse_dates=['date','known','local_known']).query("market=='TR' and bps==15").set_index('date')
    pd.testing.assert_frame_equal(cal[['known','a','b']],q[['known','a','b']],check_dtype=False)
    x=q[(q.target!=q.target.shift(1,fill_value=1))|(q.benchmark!=q.benchmark.shift(1,fill_value=0))]
    pd.testing.assert_frame_equal(book,x[['known','target','benchmark']].rename(columns={'benchmark':'target_benchmark'}),check_dtype=False)
    z=[];out={}
    for method in ['U75','MOMENTUM_2020']:
        _,o=d.compute(t,method,cal,book);r=d.orders(method);assert len(o)==len(r)
        k=['date','kind','ticker'];f=['price','signed_notional','fee'];a,b=[i[i.date<end].set_index(k).sort_index() for i in [o,r]]
        assert a.index.equals(b.index)
        gap=abs(a[f]-b[f]);assert gap.notna().all().all() and gap.max().max()<1.e-7
        z.append(dict(fonte=method,movimenti=len(a),massimo=gap.max().max(),date_diverse=0))
        out[method]=(o,r)
    save(z,'movimenti');print(z)
    return t,cal,book,out
def override(a):
    old=rr.ranks
    def ranks(cal,until):
        z=old(cal,until)
        for day,g in z.items():
            stamp=g.formation.iloc[0].strftime('%Y-%m-%d')
            if stamp>='2026-11-02':continue
            u=a[a.date==stamp].set_index('ticker').loc[g.index]
            np.testing.assert_array_equal(u['rank'],g['rank'])
            g['rank']=u['rank'];g['score']=u.score
        return z
    rr.ranks=ranks
def sources(qq,t,cal,order,reg):
    q=pd.read_csv('W09/TR_piani.csv',parse_dates=['date','known']);assert same(qq,q).all() and (qq.date==q.date).all()
    steps=[];j=order[order.signed_notional>0]
    u=labels()
    for theme,m,ticker,alt,pat in eventi:
        n=u.ticker.iloc[ids(u,ticker)];alt0=u.ticker.iloc[ids(u,alt)]
        check=qq[qq.date.dt.strftime('%Y-%m')==m]
        for x in check.itertuples():
            src=x.source.split('|');pos='a' if n==x.a else 'b' if n==x.b else ''
            buy=j[(j.ticker==n)&(j.date<=x.known)]
            c=cal.loc[x.formation]
            steps.append(dict(tema=theme,decisione=x.date.date(),informazioni=x.known.date(),tipo=x.kind,nel_piano=int(bool(pos)),nel_donatore=int(n in src),ultima_compera=buy.date.max().strftime('%Y-%m-%d') if len(buy) else '',in_U75=int(n in (c.a,c.b)),regionale=int(n in x.region.split('|')),via=getattr(x,'via_'+pos) if pos else '',rango=reg.loc[(reg.ticker==n)&(reg.date.str[:7]==m),'rank'].iloc[0],rango_alternativa=reg.loc[(reg.ticker==alt0)&(reg.date.str[:7]==m),'rank'].iloc[0]))
    save(steps,'episodi')
def main():
    valid();reg=regrade();override(reg)
    p=readplan();t,cal,book,tab=port()
    base=p[p.origin_a.notna()][['date','known','origin_a','origin_b']].rename(columns={'origin_a':'a','origin_b':'b'}).reset_index(drop=True)
    o,r=tab['MOMENTUM_2020'];results=[]
    for label,orders,fmt,cut in [('archivio',r,2,end),('rigenerato14',o,1,end),('rigenerato',o,0,end),('prefisso',r,2,pd.Timestamp('2024-06-14'))]:
        y,m,rev=rr.run(t,orders,cal,cut,False,fmt)
        ref=base[base.date<=cut];assert y[['date','known']].equals(ref[['date','known']])
        a=same(y,ref);b=match(y,ref)
        results.append(dict(versione=label,formazioni=len(y),mesi=len(m),revisioni=len(y)-len(m),stesso_ordine=a.sum(),stessa_coppia=b.sum(),scarti_ordine=' '.join(y.date[~a].dt.strftime('%Y-%m-%d')),scarti_coppia=' '.join(y.date[~b].dt.strftime('%Y-%m-%d'))))
        print(results[-1],flush=True)
        if fmt==2:assert a.all()
        if label=='archivio':
            y.to_csv(P/'scelte.csv',index=False);sources(y,t,cal,r,reg)
            m.to_csv(P/'regione.csv',index=False)
    save(results,'replica')
if __name__=='__main__':main()
