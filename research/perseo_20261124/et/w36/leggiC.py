"""Riscontro degli esiti e degli incroci ripetibile dal solo ZIP privato."""
from pathlib import Path
import numpy as np,pandas as pd,hashlib
p=Path(__file__).resolve().parent
q=p/'privato'
uc=pd.read_csv(q/'universiC.csv.gz')
config=pd.read_csv(p/'configurazioni.csv').to_numpy()
assert len(uc)==93*122 and len(config)==312
def save(k,data):
    pd.DataFrame(data).to_csv(p/(k+'.csv'),index=False,float_format='%.11g')
def metrics(v,d):
    assert (v>0).all()
    r=np.diff(v,axis=-1)/v[:,:-1]
    dd=np.min(np.log(v)-np.maximum.accumulate(np.log(v),axis=-1),axis=-1)
    g=100*np.expm1(np.log(v[:,-1]/v[:,0])*365.2425/(d[-1]-d[0]).days)
    s=r.mean(1)*np.sqrt(252)/np.sqrt((np.minimum(0,r)**2).mean(1))
    return np.stack([g,100*np.expm1(dd),-g/(100*np.expm1(dd)),s],axis=1)
measures=['CAGR','maxDD','Calmar','Sortino']
questions=uc.domanda.drop_duplicates().tolist()[:-1]
n=0;freq=[];free=[];checked=0
for (m,g),x in uc.groupby(['area','gruppo']):
    with np.load(q/f'run_{g}_{m}.npz') as ar:
        mo=ar['mo'];dates=pd.DatetimeIndex(ar['dates'])
        ctrl=ar['v3'][ar['r3'][:3]]
    with np.load(q/f'rami_{g}_{m}.npz') as ar:
        labels=ar['metodi'].tolist()
        v=ar['v'];last=ar['last'];ch=ar['choices'];score=ar['score']
        assert np.all(v[:,0]==10000) and ch.shape==(37,82)
        assert np.all(last[:25]==-1) and np.all(last[25:]==mo[24:-2]) and (mo[25:-1]-last[25:]>=18).all()
        assert np.isfinite(score).all() and (score[:25]==0).all()
        assert np.array_equal(score.argmax(1),ch[0])
        assert (v[:,mo[25]]>0).all()
        if 'ordini' in ar:
            bounds=ar['lim'];allf=ar['ordini'];hashes=ar['hash']
            for i,nav in enumerate(v):
                fills=allf[bounds[i]:bounds[i+1]]
                assert hashlib.sha256(nav.tobytes()+fills.tobytes()).hexdigest()==hashes[i]
                checked+=1
        for cut,period in [(0,'intero'),(mo[25],'dopo25')]:
            obs=x[x.periodo==period].set_index(['domanda','variante'])[measures]
            arr=metrics(v[:,cut:],dates[cut:])
            ref=metrics(ctrl[:,cut:],dates[cut:])
            for k,calc in enumerate(arr):
                if k==0:pair=('scelta','libera')
                else:
                    a,b=labels[k].rsplit('_',1)
                    pair=(a,{'0':'base','1':'rivalutato','T':'trasferito'}[b])
                np.testing.assert_allclose(calc,obs.loc[pair].values,rtol=0,atol=2.e-8)
                n+=1
            for i,lab in enumerate(['BP','TEMPI','RELATIVA']):
                free.append([m,g,period,lab,*ref[i],*arr[0],*(arr[0]-ref[i])])
        for k in questions:
            j,r,y=[labels.index(k+'_'+a) for a in ('0','T','1')]
            switches=(ch[y,25:]!=ch[r,25:]).sum()
            aa=config[ch[r,25:]];bb=config[ch[y,25:]]
            freq.append([m,g,k,switches,*list((aa!=bb).sum(0))])
            if k=='rinvio':
                assert (config[ch[j],7]==0).all() and (config[ch[y],7]==1).all()
                np.testing.assert_equal(config[ch[j],:7],config[ch[r],:7])
            if k=='tre':
                for idx,w in [(j,[0,0,1]),(y,[1,1,2]),(r,[1,1,2])]:
                    assert np.all(config[ch[idx],3:6]==w)
            if k=='tre_libera':
                assert np.all(config[ch[j],3:5]==0) and np.all(config[ch[y],3:5]==1)
                assert np.all(config[ch[j],5]!=2) and np.all(config[ch[y],5]!=1)
save('scelteC',pd.DataFrame(freq,columns='area gruppo domanda mesi_diversi base stop azione coda recupero soglia coppia rinvio'.split()))
save('cataloghiC',uc[uc.gruppo=='FULL'])
fr=pd.DataFrame(free,columns=['area','gruppo','periodo','base']+[tag+k for tag in ['rif_','libera_','delta_'] for k in measures])
save('liberaC',fr)
summary=[]
for (period,k,m),d in uc[uc.domanda!='scelta'].groupby(['periodo','domanda','area']):
    x={name:v.set_index('gruppo')[measures] for name,v in d.groupby('variante')}
    comparisons=dict(fisso=x['fisso1']-x['fisso0'],trasferito=x['trasferito']-x['base'],rivalutato=x['rivalutato']-x['base'],solo_riesame=x['rivalutato']-x['trasferito'])
    for how,z in comparisons.items():
        h=z.drop(index='FULL');pre=comparisons['trasferito'].drop(index='FULL')
        win=(h.Calmar>1.e-9)&(h.Sortino>1.e-9)
        lose=(h.Calmar< -1.e-9)&(h.Sortino< -1.e-9)
        eq=(h.Calmar.abs()<1.e-9)&(h.Sortino.abs()<1.e-9)
        up=win&(pre.Calmar< -1.e-9)&(pre.Sortino< -1.e-9)
        down=lose&(pre.Calmar>1.e-9)&(pre.Sortino>1.e-9)
        summary.append([m,period,k,how,*z.loc['FULL'],*h.median(),win.sum(),lose.sum(),eq.sum(),30-win.sum()-lose.sum()-eq.sum(),up.sum(),down.sum()])
save('panieriC',pd.DataFrame(summary,columns=['area','periodo','domanda','metodo',*measures,*['med_'+k for k in measures],'entrambi','peggio','pari','discordi','da_perdita_a_vantaggio','da_vantaggio_a_perdita']))
print('W36C',n,'misure di conto sui due periodi,',checked,'impronte di saldi e ordini complete')
