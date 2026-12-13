"""Exploratory HF10B. Can the binary warning be used on real choices?"""
from piani10 import *
from previsioni10 import pr, J

def warn_model(p):
    def fields(keys):return [k+f for k in ['diff_','near_diff_'] for f in keys]
    start=pr.PAIR+fields(['R20','R40','R60','R80','R100','G20','G40','G60'])
    change=fields(['D20','D40','D60'])
    p=p.assign(near_warn=p.near&p.warning)
    fits=[]
    for arm,cols in [('Controllo',start),('D',start+change)]:
        pred,fit=pr.predict(p,cols,['warning','near_warn'],pr.TP,'pos')
        fits.append(fit.assign(ref=arm))
        if arm=='Controllo':out=pred[J+['latest']].copy()
        for t in pr.TP:
            out[arm+'_'+t]=pred['Base_'+t]
            out[arm+'W_'+t]=pred['Estesa_'+t]
    save('avviso_fit',pd.concat(fits,ignore_index=True))
    save('avviso_previsioni',out,True)
    return out

def verify(ver,pred):
    d=read(ver+'_coppie',True)
    add=pred[J+[f'{a}W_{t}' for a in ('Controllo','D') for t in pr.TP]]
    d=d.merge(add,on=J,validate='1:1')
    for a in ['D','Controllo']:
        for t in pr.TP:np.testing.assert_allclose(d.set_index(J).sort_index()[a+'_'+t],pred.set_index(J).sort_index()[a+'_'+t],atol=1e-12,rtol=0.)
    s={};rows=[]
    for m,h in d[d.valid].groupby('market'):
        for scope,v in [('all',h),('near',h[h.near])]:
            for a in ['Controllo','D']:
                for t in pr.TP:
                    e=(v[t]-v[a+'_'+t])**2-(v[t]-v[a+'W_'+t])**2
                    s[m,t,scope,a]=e.groupby(v.date.dt.strftime('%Y-%m')).mean()
        q=h[h.common&h.near]
        for year,g in q.groupby(q.date.dt.year):
            z=g[g.warning]
            rows.append(dict(version=ver,market=m,year=year,n=len(z),months=z.date.nunique(),
                             wins=z.error.sum(),rate=z.error.mean(),monthly=z.groupby('date').error.mean().mean(),
                             other=g[~g.warning].error.mean(),delta=z.delta.mean()))
    assert len(s)==24
    return family(s,['market','target','scope','ref'],ver),pd.DataFrame(rows)

def decisions(z):
    s=pd.read_pickle('tmp/actions.pkl')
    f=z.set_index(H)[['D20','D40','D60']].mean(axis=1)
    def side(key):return f.reindex(pd.MultiIndex.from_frame(s[K+[key]])).set_axis(s.index)
    s['warn']=side('old').lt(-EPS)&side('challenger').gt(EPS)
    s['near']=s.inside&s.position.eq(s.old_position+1)&s.gap.abs().le(1+EPS)
    out=[]
    for (m,t),g in s.groupby(K):
        for mode,mask in [('fascia',g.same),('vicini',True)]:
            use=g.near&g.warn&mask
            net=np.where(g.action.eq(0),0.,np.where(use,.0025*g.weight-g.cost,-1.))
            proposal,choice=ranking.choose(g.assign(net=net),'net') if g.cost_ok.all() else (0,0)
            assert not choice or g.loc[g.action.eq(choice),'warn'].item()
            out.append(dict(market=m,date=t,mode=mode,near=(g.near&mask).sum(),alerts=use.sum(),
                net_positive=(use&(net>EPS)).sum(),proposal=proposal,veto=proposal!=choice,choice=choice))
    save('avviso_azioni',pd.DataFrame(out))
def run(z,p):
    pred=warn_model(p)
    r,a=zip(*(verify(v,pred) for v in ['base','D2']))
    save('avviso_bande',pd.concat(r,ignore_index=True))
    save('avviso_anni',pd.concat(a,ignore_index=True))
    decisions(z)

if __name__=='__main__':
    from previsioni10 import pairs
    v8.ORDER=ORDER10
    z=pd.read_pickle('tmp/quality.pkl')
    x,o,y=v8.outcomes('base')
    run(z,pairs(z,x))
