"""Re-use HF08's exact score distances, roster, veto flags and transition cost budgets."""
from pathlib import Path
import sys
import crescita as growth
ROOT=Path('../hf08_ranking').resolve()
sys.path.insert(0,str(ROOT))
import conto08 as prev
from conto08 import *
import conti
import verifica as v8
MAIN=['Insieme','Momentum','Crescita','Integrata']
OTHER=['Settimane','Completa','Avviso','Conferma']
ARMS=MAIN+OTHER
COMPARE=[('Integrata',a) for a in MAIN[:-1]]+[('Crescita','Momentum')]
v8.ORDER=['Ordine']+MAIN+['Settimane']
def prior(name):
    return pd.read_csv(ROOT/'results'/(name+'.csv.xz'),parse_dates=['date'],float_precision='round_trip')

def features():
    ref=prior('classifiche')
    z=select_panel().query('in10').copy()
    z=z.merge(ref.drop(columns=['rank_known','plan_known','archive_fallback']),on=K+['position'],validate='1:1')
    z=z.sort_values(K+['position']).reset_index(drop=True)
    assert len(z)==2460 and not z.duplicated(H).any()
    rows=[]
    for m,h in z.groupby('market'):
        with np.load(P/'corrette'/f'{m}.npz') as raw:
            dates=pd.DatetimeIndex(raw['dates'])
            prices=raw['close'];names=pd.Index(raw['names'])
        for t in h.itertuples():
            j=names.get_loc(t.ticker)
            k=dates.searchsorted(t.date)
            p=prices[:k,j]
            g=growth.measure(p)
            assert g and g['missing']==t.gaps and dates[k-1]<t.date
            assert pd.Timestamp(t.latest)<t.date
            assert dates[np.flatnonzero(np.isfinite(p)&(p>0))[-1]]==pd.Timestamp(t.latest)
            rows.append(dict(row=t.Index,**g))
    z=z.join(pd.DataFrame(rows).set_index('row'))
    for src,key in [('G','Crescita'),('R63','Momentum'),('G60','Settimane')]:
        z[key]=(z.groupby(K)[src].rank(method='average')-1)/9
    z['Integrata']=(z.Vol+z.Stabilita+z.Crescita)/3
    for a in MAIN[1:]+['Settimane']:
        order=z.sort_values(K+['group',a,'position'],ascending=[True,True,True,False,True])
        z['rank_'+a]=order.groupby(K).cumcount()+1
    assert z.groupby(K).G.size().eq(10).all() and z.G.between(0,1).all()
    z.to_pickle('tmp/quality.pkl')
    save('indicatori',z[K+['position','latest','group','gaps','G21','G63','G','G60','R21','R63','n21','n63','Vol','Stabilita']+MAIN+['Settimane']+['rank_'+a for a in v8.ORDER]],True)
    return z

def actions(z):
    raw=pd.read_csv(S/'r01_previsioni.csv.gz',usecols=ID+['old','challenger','keep'],parse_dates=['date'])
    s=prior('azioni').merge(raw,on=ID,validate='1:1')
    assert len(s)==2619 and s.action.eq(0).sum()==174
    s=s.sort_values(ID).reset_index(drop=True)
    f=z.set_index(H)
    def side(key):return f.reindex(pd.MultiIndex.from_frame(s[K+[key]])).set_axis(s.index)
    old,new=side('old'),side('challenger')
    assert s.inside.eq(old.position.notna()&new.position.notna()).all()
    assert s.same.eq(old.group.eq(new.group)).all()
    assert s.loc[s.inside,'old_position'].eq(old.loc[s.inside,'position']).all()
    d=new.G-old.G
    s['diff_G']=d
    s['diff_R63']=new.R63-old.R63
    for a in MAIN+['Settimane','Completa']:
        key='Integrata' if a=='Completa' else a
        better=new[key]-old[key]
        valid=s.same & (~s.missing64 if a=='Completa' else True)
        values=np.where(s.action.eq(0),0.,budget(better,s.weight,valid))
        if a=='Insieme':np.testing.assert_allclose(s.Insieme,values,atol=1.e-14,rtol=0.)
        s[a]=values
    near=s.inside & s.position.eq(s.old_position+1)&s.gap.abs().le(1+EPS)
    confirm=growth.confirmed(near,new.Vol.gt(old.Vol+EPS),new.Stabilita.gt(old.Stabilita+EPS),d.gt(EPS))
    s['Avviso']=np.where(s.action.eq(0),0.,np.where(near&s.agree,s.Sempre,-1.))
    s['Conferma']=np.where(s.action.eq(0),0.,np.where(confirm,s.Sempre,-1.))
    assert s.Avviso.gt(0).sum()==11 and (s.Conferma<=s.Avviso).all()
    assert np.isfinite(s[ARMS].to_numpy()).all()
    s.to_pickle('tmp/actions.pkl')
    save('azioni',s[ID+['slot','position','old_position','weight','cost','veto','gap','same','missing64','diff_G','diff_R63']+ARMS],True)
    rows=[]
    for (m,t),g in s.groupby(K):
        for arm in ARMS:
            proposal,action=ranking.choose(g.assign(net=g[arm]-g.cost),'net') if g.cost_ok.all() else (0,0)
            sel=g.set_index('action').loc[action]
            assert action==0 or sel[arm]>0
            rows.append(dict(market=m,date=t,arm=arm,n=len(g)-1,available=(g[arm]>0).sum(),
                    pre=proposal,choice=action,veto=proposal!=action,position=sel.position,old_position=sel.old_position,
                    weight=sel.weight,cost=sel.cost,missing=sel.missing64))
    common=pd.DataFrame(rows)
    save('scelte_comuni',common)
    print(common.assign(change=common.choice.ne(0)).groupby(['market','arm']).change.sum().unstack())
def accounts():
    conti.ARMS=ARMS
    conti.native()
    conti.run_d2()
if __name__=='__main__':
    actions(features())
