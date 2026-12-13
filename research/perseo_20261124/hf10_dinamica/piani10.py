"""Reproduce the HF09 controls, extend the signals, keep the same eligible actions."""
from pathlib import Path
import sys
LAST=Path('../hf09_crescita').resolve()
sys.path.insert(0,str(LAST))
import piani09 as old9
from piani09 import *
import dinamica as dyn
from dinamica import HORIZONS

REFS=['Insieme','Settimane','Livello']
CAND=['Variazione','Dinamica']
SINGLE=['Breve','Media','Lunga']
MAIN=REFS+CAND+SINGLE+['Filtro']
ARMS=MAIN
OTHER=[]
COMPARE=[(k,b) for k in CAND for b in REFS]+[('Dinamica','Variazione')]+[(a,'Livello') for a in SINGLE]+[('Filtro','Settimane')]
ORDER10=['Ordine']+MAIN[:-1]
RANGE=[f'{a}{h}' for a in 'GDA' for h in HORIZONS]
def features():
    z=old9.features()
    old9.actions(z)
    rows=[]
    for m,h in z.groupby('market'):
        with np.load(P/'corrette'/f'{m}.npz') as raw:
            dates=pd.DatetimeIndex(raw['dates'])
            prices=raw['close'];names=pd.Index(raw['names'])
        for t in h.itertuples():
            j=names.get_loc(t.ticker)
            k=dates.searchsorted(t.date)
            r=dyn.measure(prices[:k,j])
            assert r and r['G60']==t.G60 and dates[k-1]<t.date
            rows.append(dict(row=t.Index,**r))
    ext=pd.DataFrame(rows).set_index('row')
    z=z.drop(columns='G60').join(ext)
    assert np.isfinite(ext.to_numpy()).all()
    scores=(z.groupby(K)[RANGE].rank(method='average')-1)/9
    assert (scores.G60==z.Settimane).all()
    for arm,fields in zip(['Livello']+CAND,['G','GD','GDA']):
        z[arm]=scores[[f'{a}{h}' for a in fields for h in HORIZONS]].mean(axis=1)
    for arm,h in zip(SINGLE,HORIZONS):
        z[arm]=scores[[f'{a}{h}' for a in 'GDA']].mean(axis=1)
    np.testing.assert_allclose(z.Dinamica,z[SINGLE].mean(axis=1))
    v8.ORDER=ORDER10
    for a in MAIN[2:-1]:
        order=z.sort_values(K+['group',a,'position'],ascending=[True,True,True,False,True])
        z['rank_'+a]=order.groupby(K).cumcount()+1
    z.to_pickle('tmp/quality.pkl')
    save('indicatori',z[K+['position','latest','group','gaps','R21','R63','Vol','Stabilita']+list(ext)+MAIN[:-1]+['rank_'+a for a in ORDER10]],True)
    return z

def actions(z):
    s=pd.read_pickle('tmp/actions.pkl')
    f=z.set_index(H)
    def side(key):return f.reindex(pd.MultiIndex.from_frame(s[K+[key]])).set_axis(s.index)
    old,new=side('old'),side('challenger')
    s['missing101']=old.gaps101.gt(0)|new.gaps101.gt(0)
    s['old_D60']=old.D60
    s['new_D60']=new.D60
    for arm in MAIN[:-1]:
        values=np.where(s.action.eq(0),0.,budget(new[arm]-old[arm],s.weight,s.same))
        if arm in REFS[:2]:np.testing.assert_allclose(s[arm],values,atol=1.e-14,rtol=0.)
        s[arm]=values
    gate=old.D60.lt(-EPS)&new.D60.gt(EPS)
    s['Filtro']=np.where(s.action.eq(0),0.,np.where(gate,s.Settimane,-1.))
    assert (s.Filtro<=s.Settimane).all() and np.isfinite(s[ARMS].to_numpy()).all()
    s.to_pickle('tmp/actions.pkl')
    save('azioni',s[ID+['slot','position','old_position','weight','cost','veto','gap','same','missing101','old_D60','new_D60']+ARMS],True)
    rows=[]
    for (m,t),g in s.groupby(K):
        for arm in ARMS:
            proposal,action=ranking.choose(g.assign(net=g[arm]-g.cost),'net') if g.cost_ok.all() else (0,0)
            sel=g.set_index('action').loc[action]
            assert action==0 or sel[arm]>0
            rows.append(dict(market=m,date=t,arm=arm,n=len(g)-1,available=(g[arm]>0).sum(),
                    pre=proposal,choice=action,veto=proposal!=action,position=sel.position,old_position=sel.old_position,
                    weight=sel.weight,cost=sel.cost,missing=sel.missing101))
    common=pd.DataFrame(rows)
    save('scelte_comuni',common)
    print(common.assign(change=common.choice.ne(0)).groupby(['market','arm']).change.sum().unstack())
def accounts():
    conti.ARMS=ARMS
    conti.native()
    conti.run_d2()
if __name__=='__main__':
    actions(features())
