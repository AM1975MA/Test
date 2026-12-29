"""F06B. Dopo il calcolo principale, stessi argomenti di prova.py."""
import prova as p
from prova import np,pd,P,m,days,mo,ix,old,data,plan,distanze,scenarios,info,write
assert __debug__
base=p.sim
def extra(*a,variante,**kw):
    return base(*a,variante='E' if 'E' in variante else 'G',blocca_prezzo='Q' in variante,**kw)
p.sim=extra
with np.load(f'rebuild/senza/grid_{m}d2.npz') as z:
    np.testing.assert_array_equal(days,z['dates'])
    cl=np.where(z['low_observed'][:,ix],z['C'][:,ix],np.nan)
bm=int(data['bm'])
def relativo(k,prices):
    # La prima seduta del mese t riceve solo dati antecedenti.
    ret=np.full_like(prices,np.nan)
    for t in range(2,len(mo)-1):
        a,b=mo[t-1]-1,mo[t]-1
        if b>=k:break
        assert a<b<mo[t]
        ret[mo[t]:min(k,mo[t+1])]=prices[b]/prices[a]-1
    return ret
r=relativo(len(days),cl)
for cut in [mo[37],mo[71]+8,mo[81]]:
    limited=cl.copy();limited[cut:]=np.nan
    np.testing.assert_array_equal(relativo(cut,limited)[:cut],r[:cut])
rr=np.column_stack([r,np.full(len(days),np.nan)])
op=data['op'];div=data['div']
earning=np.column_stack([(op[1:]+div[1:])/op[:-1]-1,np.zeros(len(days)-1)])
local=[]
def adjust(a,g,name,period):
    ids,w,*rest=a
    first,second=ids.T
    i=np.arange(len(first))
    ok=(first!=second)&(w[:,0]>w[:,1])&(w[:,1]>0)
    rx=rr[i,first];ry=rr[i,second];rb=rr[:,bm]
    available=np.isfinite(rx)&np.isfinite(ry)&np.isfinite(rb)
    weak=available&(rx<ry)&(rx<rb)
    sel=(i>=(0 if period=='lungo' else mo[48]))&(i<mo[-1]-1)
    results={'':a}
    for v,mask in [('A',ok),('T',ok&weak)]:
        adjusted=w.copy()
        adjusted[mask]=.5*w[mask]+.25*w[mask].sum(1)[:,None]
        np.testing.assert_allclose(adjusted.sum(1),w.sum(1),rtol=0,atol=1.e-14)
        assert np.array_equal(adjusted>0,w>0)
        results[v]=(ids,adjusted,*rest)
        # Diagnosi teorica a ritardo addizionale di una seduta, senza costi né stop.
        ind=np.flatnonzero(mask&sel)
        re=earning[(ind+1)[:,None],ids[ind]]
        before=np.log1p((w[ind]*re).sum(1))
        after=np.log1p((adjusted[ind]*re).sum(1))
        delta=(after-before)*100
        assert np.isfinite(delta).all()
        local.append(dict(area=m,gruppo=g,periodo=period,ramo=name,formula=v,sedute=int(sel.sum()),due=int((ok&sel).sum()),senza_storia=int((ok&sel&~available).sum()),cambi=len(ind),migliori=int((delta>0).sum()),scarto_log=delta.sum(),prima_2026=delta[ind+1<mo[72]].sum(),spostamento_medio=100*(w[ind,0]-adjusted[ind,0]).sum()/max(1,len(ind))))
    return results
with np.load(P/f'{m}_testnav.npz') as past:
    for g in p.groups:
        dyn=distanze(g)
        for period,name in [('lungo','H')]+([('lungo','BP'),('breve','H'),('ponte','LIB')] if g=='FULL' else []):
            ar=adjust(plan(g,name),g,name,period)
            for sc in scenarios:
                kg='_'.join([period,g,sc,name,'G'])
                p.navs[kg]=past[kg]
                for v in ['A','T','EA','ET','EQ','EQA','EQT']:
                    p.record(period,g,sc,name,v,ar[v[-1] if v[-1] in 'AT' else ''],old if name=='LIB' else dyn)
                    if 'E' in v:assert not p.rows[-1]['nuovi_gap']
                del p.navs[kg]
        if g=='FULL':write('anteprimab',p.rows)
        info(g,len(p.rows))
write('locale',local)
p.save('extra')
info('OK',len(p.rows))
