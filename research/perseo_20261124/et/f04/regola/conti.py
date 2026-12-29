"""F04. Propagazione della sola precedenza Ridge, conti storici o con cassa prenotata."""
prenotata='--prenota' in __import__('sys').argv
import os,sys,ast,hashlib,zipfile
from pathlib import Path
from alberi import read,verify,save,OUT,F02,GROUPS
import numpy as np
from itertools import product
import pandas as pd
verify()
assert OUT.is_absolute() and F02.is_absolute()
root=Path(sys.argv[4]).resolve()
os.chdir(root)
for line in Path(__file__).with_name('sorgenti.sha256').read_text().splitlines():
    sha,name=line.split('  ');assert hashlib.sha256(Path(name).read_bytes()).hexdigest()==sha,name
# Il modulo originale genera il file temporaneo del compilatore sotto P.
import types
a=types.ModuleType('attribuzione')
a.__file__=str(OUT/'attribuzione.py')
exec(Path('attribuzione.py').read_text(),vars(a))
src=Path('attribuzione.py').read_text().split('def signals(m,g,z,loc):')[1].split('def allplans')[0]
src=src.replace("plans['pair']=data(f'W28/privato/est_{g}_{m}.npz','bp')['bp']","plans['pair']=np.ascontiguousarray(custom)")
src=src.replace("if name=='BP' or k in ['cap','br','shock']:","if k in ['cap','br','shock']:")
src=src.split('        result[name]=plan')[0]+"        return plan\n"
exec('def custom_vote(m,g,z,loc,custom):'+src,vars(a))
# L'unica differenza richiesta rispetto al motore per BP è il ritardo aggiuntivo del rientro.
es=Path('attribuzione.py').read_text().split('def engine(m,q,arrays,vol):')[1].split('def metric')[0]
es=es.replace("    exec(txt+tail,env)",'''    env['shift']=lambda h: reserve[h]
    tail=tail.replace("k+(4 if deep else 2),k+(7 if deep else 4)","k+(4 if deep else 2)+shift(h),k+(7 if deep else 4)+shift(h)")
    assert "shift(h)" in tail
    exec(txt+tail,env)''')
if prenotata:
    import inspect
    t=Path('prenota.py').read_text()
    fn=next(f for f in ast.parse(t).body if getattr(f,'name',None)=='adatta')
    exec(ast.get_source_segment(t,fn),vars(a))
    es=es.replace('exec(txt+tail,env)','env.update(buffer=.02,retry=True);exec(txt+adatta(tail),env)')
exec('def engine2(m,q,arrays,vol,reserve):'+es,vars(a))
with zipfile.ZipFile(F02) as f:
    text=f.read('F02/conto_f02.py')
    assert hashlib.sha256(text).hexdigest()=='d0462a7b3377f7cf94aed1c3728c29cff6af406b05892f930488fb3e6de227f6'
    for fn in ast.parse(text).body:
        if isinstance(fn,ast.FunctionDef) and fn.name in ['settings','construct','scores']:
            exec(ast.get_source_segment(text.decode(),fn))
options=list(product([0,1],repeat=4))
res=[]
for m in ['TR','USA','EU']:
    groups=[g for g in GROUPS if (OUT/f'corrette_{g}_{m}.npy').is_file()]
    if not groups:continue
    print(m,groups,flush=True)
    env,loc=a.prepare(m)
    book={};cases=[]
    for g in groups:
        alt=np.load(OUT/f'corrette_{g}_{m}.npy')
        z=read('seg',g,m)
        pool={}
        for i,k in enumerate(['PRIMO','SECONDO','DUE']):
            if np.array_equal(alt[:,i],z['pairs'][:,4+i]):continue
            base=a.custom_vote(m,g,env,loc,z['pairs'][:,4+i])
            for key,arr in zip(a.F,base):
                np.testing.assert_array_equal(arr,z[key][4+i])
            updated=a.custom_vote(m,g,env,loc,alt[:,i])
            pool[k]=base;pool[k+'_nuovo']=updated
            cases.append((g,k))
        book[g]=(pool,z['mo'],z['ix'][0],z['keep'])
    del env,loc
    days,ix,index,q,arrays,volume=a.market(m,book)
    end=len(days)-1
    reserve=np.zeros(end+1,int)
    engine=a.engine2(m,q,arrays,volume,reserve)
    for g,k in cases:
        pack=read('pack',g,m)
        pool,mo,_,keep=book[g]
        with np.load(f'W31/privato/distanze/{g}_I.npz') as d:dist=d[m][:,ix]
        base,new=pool[k],pool[k+'_nuovo']
        assert base[3].all() and new[3].all()
        delta=[(x[:-1]!=y[:-1]).reshape(end,-1).any(1).sum() for x,y in zip(base,new)]
        def run(plan):
            ids,w,mode,br,cp,shock,scale,shift=plan
            reserve[:]=shift
            v,fill,_=engine(m,index[ids],w,mode,dist*scale[:,None],cp,0,end,1,15,10,1,.1,shock)
            fill['id']=ix[fill['id']]
            return v,fill
        def compare(policy,vo,fo,vn,fn,pick):
            n=int(np.flatnonzero(pack['nomi_operativi']==k+'_C_'+policy)[0])
            if not prenotata:assert np.array_equal(vo,pack['saldi'][pack['ix_operativi'][n]])
            if not prenotata:assert np.array_equal(fo,pack['elenco'][pack['riga'][slice(*pack['lim'][n:n+2])]])
            mo_diff=((inherited if prenotata and policy=='R' else pack['pick'][n]%16)!=pick).sum()
            x=a.metric(vo,days);y=a.metric(vn,days)
            res.append(dict(area=m,gruppo=g,ramo=k,gestione=policy,sedute_nomi=delta[0],sedute_pesi=delta[1],
                sedute_modo=delta[2],mesi_regola_diversa=mo_diff,ordini_orig=len(fo),ordini_nuovi=len(fn),
                ordini_cambiati=int(not np.array_equal(fo,fn)),sedute_saldo_diverso=int((vo!=vn).sum()),
                CAGR_orig=x['CAGR'],CAGR_nuovo=y['CAGR'],delta_pp=y['CAGR']-x['CAGR'],
                MaxDD_orig=x['MaxDD'],MaxDD_nuovo=y['MaxDD'],variazione_finale=vn[-1]-vo[-1]))
        old0=settings(base,0,slice(0))
        v0,f0=run(old0)
        adj=[settings(new,c,slice(0)) for c in range(16)]
        vals=[run(pl) for pl in adj]
        compare('F',v0,f0,*vals[0],np.zeros(82,int))
        n=int(np.flatnonzero(pack['nomi_operativi']==k+'_C_R')[0])
        origin_idx=48*(4+['PRIMO','SECONDO','DUE'].index(k))
        orig_values=pack['saldi'][pack['ix_grid'][origin_idx:origin_idx+16]]
        if prenotata:orig_values=np.stack([run(settings(base,c,slice(0)))[0] for c in range(16)])
        inherited=scores(orig_values,mo,pd.DatetimeIndex(days)).argmax(0)
        if not prenotata:np.testing.assert_array_equal(inherited,pack['pick'][n]%16)
        oldpl=construct([settings(base,c,slice(0)) for c in range(16)],inherited,mo)
        v1,f1=run(oldpl)
        choice=scores(np.stack([v for v,_ in vals]),mo,pd.DatetimeIndex(days)).argmax(0)
        v2,f2=run(construct(adj,choice,mo))
        compare('R',v1,f1,v2,f2,choice)
        print(g,k,delta,round(res[-2]['delta_pp'],6),round(res[-1]['delta_pp'],6),flush=True)
        save('prenotata.csv' if prenotata else 'conto.csv',res)
