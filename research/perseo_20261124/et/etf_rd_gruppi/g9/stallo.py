"""Solo diagnosi. Non sono previsioni, non vengono usate per decidere."""
from impara import *
from itertools import combinations
def main():
    configure();fac=factories();soglie=[];fut=[];allsets=[];base={}
    for m in AREAS:
        with np.load(f'sim8/{m}_mercato.npz') as env:mo=env['mo'];days=env['days']
        ref=load(P9/f'{m}_conto.npz')
        for sc in SC:
            for tag in ['Z','RQ','G9','F']:
                y=ref[sc+tag];d,orig=times(y);pos=np.arange(len(y));p=slice(mo[24]+1,mo[60]+1)
                for mm in [0,.001,.01,.03,.05]:
                    age=pos-np.maximum.accumulate(np.where(d>=-mm,pos,0))
                    if mm==0:np.testing.assert_array_equal(age,orig)
                    j=mo[24]+1+age[p].argmax();start=j-age[j]
                    soglie.append(dict(area=m,scenario=sc,modello=tag,tolleranza_pct=100*mm,stallo=(age[p]>=63).sum(),massimo=int(age[j]),
                       ultimo_recupero=str(days[start])[:10],fine_intervallo=str(days[j])[:10]))
        if m!='TR':continue
        e=area(m);a=load(R/'TR_FULL_eventi.npz');x=load(P9/'TR_FULL_costi.npz')
        h=a['h'];sel=(h>=mo[24])&(h<mo[60]);ids=np.flatnonzero(sel);assert len(ids)==47
        fast,py,_=cover(e,'FULL',fac);flags={'Z':sel&False,'futuro_c1':sel&(x['mat'][:,0,0]>1.e-7),'futuro_quattro':sel&(x['mat'][:,:,0].min(1)>1.e-7)}
        for sc in SC:
            for tag,test in flags.items():
                plan=swapplan(a,test);y,o,_=fast(sc,plan);py(sc,plan,y,o)
                v=metric(y,mo);v['durata']=times(y)[1][mo[24]+1:mo[60]+1].max()
                if tag=='Z':base[sc]=v;verify(y,o,ref[sc+'Z'],ref[sc+'Zo'])
                fut.append(dict(scenario=sc,diagnosi=tag,n=test.sum(),**v))
        for n in (1,2):
            for index,comb in enumerate(combinations(ids,n)):
                test=np.zeros(len(h),bool);test[list(comb)]=True
                plan=swapplan(a,test)
                for sc in SC:
                    y,o,_=fast(sc,plan);v=metric(y,mo);z=base[sc]
                    if index==0:py(sc,plan,y,o)
                    allsets.append(dict(n=n,combinazione=index,scenario=sc,**{k:v[k]-z[k] for k in ['stallo','calo','ord22','forti','finale','triennio']},
                        durata=times(y)[1][mo[24]+1:mo[60]+1].max()-z['durata']))
            print(n,len(allsets),flush=True)
    tab(soglie,'soglie');tab(fut,'futuro');d=tab(allsets,'coppie_TR',True);assert len(d)==6*(47+47*46//2)
    rows=[]
    for n in [1,2]:
        for label,sc in [(k,[k]) for k in SC]+[('c1_e_c2',SC[:2]),('sei',SC)]:
            v=d[(d.n==n)&d.scenario.isin(sc)];g=v.groupby('combinazione')
            assert (g.size()==len(sc)).all()
            a=g.stallo.max();b=g.calo.min();c=g.ord22.min();f=g.forti.min();s=g.finale.min();u=g.durata.max()
            ok=(s>=-1.e-7)&(f>=-1.e-8)&(b>=-2)&(a<=-40)
            rows.append(dict(n=n,scenari=label,tentativi=len(a),stallo40=(a<=-40).sum(),durata40=(u<=-40).sum(),
                 ord10=(c>=10).sum(),forti_saldo_calostallo=ok.sum(),anche22=(ok&(c>1.e-8)).sum(),anche22_10=(ok&(c>=10)).sum(),
                 miglior_delta22_con_vincoli=c[ok].max(),massima_riduzione_stallo=-a.min(),massima_riduzione_durata=-u.min(),massimo_delta22=c.max()))
    tab(rows,'possibilita')
if __name__=='__main__':main()
