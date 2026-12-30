"""Verifica di F23 dai soli calendari e saldi, indipendente dal motore di simulazione.

Il comando --collaudo accetta soltanto gli archivi pregressi e non scrive CSV.
Su un'area singola esegue le stesse verifiche in sola lettura.
"""
from pathlib import Path
from contextlib import ExitStack
from math import prod, isclose
import csv, sys
import numpy as np

assert __debug__
AREE=('TR','USA','EU')
GRUPPI=['FULL']+[f'{i:02}{l}' for i in range(1,16) for l in 'AB']
SCENARI=('c1','c2','s1','s2')
REGOLE='HABCDE'
DEST=Path(__file__).parent
EPS=1.e-8
CRITERI=('stallo_ok','ordinari_ok','calo_ok','continui_ok','forti_ok','numero_ok',
         'stallo82_ok','dd82_ok','cagr_ok')

def distanza(v):
    """Età in sedute dal massimo più recente, incluso un eventuale pareggio."""
    age=np.empty(len(v),np.int32)
    peak=0.
    for i,x in enumerate(v):
        if x>=peak:
            peak,day=x,i
        age[i]=i-day
    return age

def indicatori(v,d,mo,strong):
    assert len(v)==len(d) and np.isfinite(v).all() and (v>0).all() and v[0]==10000.
    age=distanza(v)
    levels=v[mo]
    monthly=levels[1:]/levels[:-1]
    assert isclose(prod(monthly),v[-1]/v[0],abs_tol=1.e-10)
    dur=(d[-1]-d[0])/np.timedelta64(1,'D')
    high=v[np.arange(len(v))-age]
    draw=100*(v/high-1)
    assert draw.min()<=0 and draw.max()==0
    a,b=mo[24],mo[60]
    ix=np.arange(a+1,b+1)
    local=v[a:b+1]
    local_age=distanza(local)
    dd_local=local/local[np.arange(len(local))-local_age]
    subs=age[ix]
    j=ix[subs.argmax()]
    p=j-age[j]
    recovery=next((k for k in range(j+1,len(v)) if v[k]>=v[p]),None)
    def cnt(t0,t1,bound=63):
        return int((age[mo[t0]+1:mo[t1]+1]>=bound).sum())
    x=np.arange(len(monthly))
    normal=(x>=24)&(x<47)&~strong
    tr=(x>=24)&(x<60)
    def ret(index):
        return 100*(prod(monthly[index])-1.)
    above=(monthly>=1.1*(1.-1.e-12))
    rv=dict(sedute=b-a,n22=int(normal.sum()),n_forti=int(strong.sum()),
            stallo=cnt(24,60),stallo22=cnt(24,36),stallo23=cnt(36,48),stallo24=cnt(48,60),
            stallo_azzerato=int((local_age>=63).sum()),stallo42=cnt(24,60,42),stallo84=cnt(24,60,84),
            sotto_base=int((v[ix]<v[a]).sum()),picco_pausa=str(d[p])[:10],
            recupero_pausa=str(d[recovery])[:10] if recovery is not None else '',
            attesa_max=int(subs.max()),calo_locale=100*(dd_local.min()-1),calo=draw[ix].min(),
            profondita_media=draw[ix].mean(),r36=ret(tr),ordinari=ret(normal),ord36=ret(tr&~strong),
            continui23=ret(slice(24,47)),anno22=ret(slice(24,36)),anno23=ret(slice(36,48)),anno24=ret(slice(48,60)),
            forti=ret(strong),numero=int(above[strong].sum()),saldo_finale=v[-1],
            stallo82=cnt(0,82),stallo_fuori=cnt(0,24)+cnt(60,82),stallo42_82=cnt(0,82,42),
            stallo84_82=cnt(0,82,84),DD82=draw.min(),max82=int(age.max()),
            CAGR82=100*((v[-1]/v[0])**(365.2425/dur)-1.),r82=ret(slice(None)),
            r82_senza_forti=ret(~strong),r_fuori=ret(~tr),
            forti36=ret(tr&strong),numero36=int(above[strong&tr].sum()))
    assert rv['stallo82']==rv['stallo']+rv['stallo_fuori']
    assert rv['stallo']==sum(rv['stallo'+str(t)] for t in (22,23,24))
    assert isclose((1+rv['r36']/100)*(1+rv['r_fuori']/100),v[-1]/v[0],abs_tol=1.e-10)
    assert isclose((1+rv['forti']/100)*(1+rv['r82_senza_forti']/100),v[-1]/v[0],abs_tol=1.e-10)
    return rv,monthly

def grille(z,y):
    # Criteri F22. Il calo storico tiene conto anche dei picchi precedenti il 2022.
    ck=(z['stallo']-y['stallo']>=21, y['ordinari']-z['ordinari']>=2.-EPS,
        y['calo']>=z['calo']-EPS, y['r36']>=z['r36']-EPS,
        y['forti']>=z['forti']-EPS, y['numero']>=z['numero'],
        y['stallo82']<=z['stallo82'], y['DD82']>=z['DD82']-EPS,
        y['CAGR82']>=z['CAGR82']-EPS)
    out=dict(zip(CRITERI,map(int,ck)))
    out.update(sei=int(all(ck[:6])),tutti=int(all(ck)),conserva=int(all(ck[4:6])),
               soglia42=int(z['stallo42']-y['stallo42']>=21),
               soglia84=int(z['stallo84']-y['stallo84']>=21),
               locale=int(z['stallo_azzerato']-y['stallo_azzerato']>=21))
    return out

def omissioni(prev,new,strong):
    """Differenziali senza i tre migliori mesi scelti entro ciascuna finestra."""
    out={}
    for tag,months in [('82',range(82)),('36',range(24,60)),('22',[j for j in range(24,47) if not strong[j]])]:
        order=sorted(months,key=lambda j:new[j]/prev[j],reverse=True)
        assert len(order)>3
        out['senza3_'+tag]=100*(prod(new[order[3:]])-prod(prev[order[3:]]))
    return out

def area(m,collaudo=False):
    catalogo={};counts={}
    with ExitStack() as stack:
        def load(source,tag):
            return stack.enter_context(np.load(f'{source}/{m}_{tag}.npz'))
        old=load('sim3','nav')
        previous=load('sim22','nav')
        nav=previous if collaudo else load('sim23','nav')
        cal=load('sim8','mercato')
        z0=load('sim13r','nav'); g0=load('sim17r','nav')
        d=old['days']
        for z in [nav,z0,g0,previous,cal]:np.testing.assert_array_equal(z['days'],d)
        assert np.all(np.diff(d)>np.timedelta64(0,'D'))
        names,mo=np.unique(d.astype('datetime64[M]'),return_index=True)
        np.testing.assert_array_equal(mo,cal['mo'])
        np.testing.assert_array_equal(names,np.arange('2020-01','2026-12',dtype='datetime64[M]'))
        assert mo[-1]==len(d)-1 and d[-1]==np.datetime64('2026-11-02')
        for group in GRUPPI:
            h=old[f'lungo_{group}_c1_H'][mo]
            strong=h[1:]/h[:-1]>=1.1
            if m=='TR' and group=='FULL':
                assert strong.sum()==13 and list(np.where(strong[24:47])[0])==[6]
            for sc in SCENARI:
                key=f'lungo_{group}_{sc}_'
                controls={'Z':z0[key+'Z'],'g':g0[key+'g'],'T':previous[key+'T'],'P':previous[key+'P']}
                for k in 'Zg':np.testing.assert_array_equal(nav[key+k],controls[k])
                if not collaudo:controls.update({k:nav[key+k] for k in REGOLE})
                for k,series in controls.items():
                    val,monthly=indicatori(series,d,mo,strong)
                    if k=='Z':ref,prev=val,monthly
                    metrics=grille(ref,val)
                    if group=='FULL':
                        catalogo[sc,k]=dict(area=m,scenario=sc,regola=k,**val,**metrics,
                                             n_criteri=sum(metrics[x] for x in CRITERI),
                                             **omissioni(prev,monthly,strong))
                        counts[sc,k]={c+'_30':0 for c in metrics}
                    else:
                        for c,passed in metrics.items():counts[sc,k][c+'_30']+=passed
    for tag,row in catalogo.items():
        row.update(counts[tag])
    return list(catalogo.values())

def confronto(rows,refdir,solo_controlli=True):
    """Confronto con tabelle prodotte altrove, a valle del calcolo."""
    def tabelle(name,extra=()):
        with (Path(refdir)/name).open() as f:
            a=list(csv.DictReader(f))
        base=('area','scenario','regola')+extra
        res={tuple(d[k] for k in base):d for d in a}
        assert len(res)==len(a)
        return res
    tab=tabelle('stallo.csv')
    parti=tabelle('stallo_panieri.csv')
    omissions=tabelle('omissioni.csv',('base','periodo')) if (Path(refdir)/'omissioni.csv').exists() else {}
    n=0
    for rec in rows:
        key=tuple(rec[t] for t in ('area','scenario','regola'))
        if solo_controlli and key[2] not in 'ZgTP':continue
        if key not in tab and key[2] in 'TP':continue
        a=tab[key];b=parti[key]
        for c,v in rec.items():
            if c in ('picco_pausa','recupero_pausa') and c in a:
                assert a[c]==v,(key,c,a[c],v)
            if c in a and c not in ('area','scenario','regola','picco_pausa','recupero_pausa'):
                value=a[c]
                if value in ('True','False'):value=int(value=='True')
                assert isclose(float(value),v,abs_tol=1.e-7,rel_tol=1.e-8),(key,c,value,v)
            if c.endswith('_30') and c[:-3] in b:
                assert int(b[c[:-3]])==v,(key,c,b[c[:-3]],v)
            if c.startswith('senza3_') and key[2]!='Z' and omissions:
                period=c.split('_')[1]
                period='ordinari' if period=='22' else period
                if not solo_controlli and (*key,'Z',period) not in omissions:continue
                v2=float(omissions[(*key,'Z',period)]['senza3'])
                assert isclose(v2,v,abs_tol=1.e-7,rel_tol=1.e-8),(key,c,v2,v)
        assert all(c in a and c in b for c in (*CRITERI,'tutti'))
        n+=1
    return n

def save(rows,name):
    with (DEST/name).open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=rows[0].keys(),lineterminator='\n')
        writer.writeheader()
        for row in rows:
            writer.writerow({k:f'{v:.12g}' if isinstance(v,float) else v for k,v in row.items()})

def run(markets=AREE,collaudo=False,compare=False):
    targets=[]
    for m in markets:
        batch=area(m,collaudo)
        targets.extend(batch)
        print(m,[{a:x[a] for a in ('regola','stallo','stallo82','ordinari','r36','calo','CAGR82','DD82','numero','n_criteri','tutti_30')}
                  for x in batch if x['scenario']=='c1' and x['regola'] in ('Z','E')],flush=True)
    old=confronto(targets,'f22/risultati')
    assert old==16*len(markets)
    print('Parità F22',old)
    if compare:
        print('Parità F23',confronto(targets,'f23/risultati',False))
    if tuple(markets)==AREE and not collaudo:
        assert len(targets)==120
        save(targets,'stallo.csv')

if __name__=='__main__':
    args=[x for x in sys.argv[1:] if x not in ('--collaudo','--confronto')]
    assert all(x in AREE for x in args)
    run(args or AREE,'--collaudo' in sys.argv,'--confronto' in sys.argv)
