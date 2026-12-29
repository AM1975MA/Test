"""F03. Verifiche condizionate agli archivi Perseo. Eseguire come indicato in REPLICA.md."""
import attribuzione as a
import numpy as np,sys,inspect,ast,csv,hashlib
from pathlib import Path
out=Path('esiti')
out.mkdir(exist_ok=True)
m=sys.argv[1]
assert m in a.A and __debug__
def prenotata(m,q,arrays,vol):
    # La prenotazione è quella dell'audit precedente. Caricare solo la definizione.
    s=Path('prenota.py').read_text()
    fn=next(x for x in ast.parse(s).body if isinstance(x,ast.FunctionDef) and x.name=='adatta')
    ns=a.__dict__.copy()
    exec(ast.get_source_segment(s,fn),ns)
    src=inspect.getsource(a.engine)
    assert src.count('exec(txt+tail,env)')==1
    exec(src.replace('exec(txt+tail,env)','env.update(buffer=.02,retry=True); exec(txt+adatta(tail),env)'),ns)
    return ns['engine'](m,q,arrays,vol)
def aggiungi(m,plans):
    # T-1 / T-127, nessuna imputazione dei prezzi agli estremi.
    with np.load(f'rebuild/senza/grid_{m}d2.npz') as z:
        t=z['tickers'];d=z['dates'];bm=list(t).index(z['bm'].item())
    with np.load(a.BASE/f'{m}.npz') as raw:
        cl=raw['close'];dates=raw['dates'];names=raw['names']
    assert np.array_equal(t[:-2],names)
    print(m,'benchmark',t[bm],flush=True)
    for g,(book,mo,first,keep) in plans.items():
        p=book['BP']
        ids=np.full_like(p[0],len(names));w=np.zeros_like(p[1])
        for i,j in zip(mo[:-1],mo[1:]):
            h=dates.searchsorted(d[i])
            assert h>=127 and dates[h]==d[i]
            ret=cl[h-1]/cl[h-127]-1
            ok=keep & np.isfinite(ret)&(cl[h-127]>0)&(cl[h-1]>0)
            ind=np.flatnonzero(ok)
            if ind.size<2:continue
            u=ind[np.lexsort((names[ind],-ret[ind]))[:2]]
            ids[i:j]=u
            w[i:j]=p[1][i].sum()/2
        book['M126']=(ids,w,*p[2:])
        if g=='FULL':
            bi=np.full_like(ids,bm)
            bw=np.zeros_like(w);bw[:,0]=1.
            book['ETF']=(bi,bw,*p[2:])
    return bm,t[bm]
def check(m,nav,f,arrays,vol,part,bp,banco=False):
    # Ripartire dai movimenti, ricostruire disponibilità preapertura, esposizione, costi e saldi.
    op,lo,pc,obs,_,med,div=arrays
    n=len(nav)
    k,j=f['day'].astype(int),f['id'].astype(int)
    q,p,fee=f['qty'],f['price'],f['fee']
    assert len(f) and np.all(q==np.floor(q)) and np.all(obs[k,j])
    np.testing.assert_allclose(fee,1.+np.abs(q*p)*bp/10000,atol=1.e-10,rtol=0)
    cost=np.bincount(k,weights=q*p+fee,minlength=n)
    pre=np.r_[10000.,10000.-np.cumsum(cost[:-1])]
    buy=q>0
    assert (f['stop'][buy]==0).all() and (p[buy]<=pc[k[buy],j[buy]]*1.02+1.e-8).all()
    cap=np.bincount(k[buy],weights=q[buy]*pc[k[buy],j[buy]]*1.02*(1+bp/10000)+1,minlength=n)
    assert np.all(cap<=pre+1.e-6) and pre.min()>=-1.e-6
    # Verifica dei carichi cumulati sul singolo strumento.
    ij,inverse=np.unique(k*op.shape[1]+j,return_inverse=True)
    ki,ji=np.divmod(ij,op.shape[1])
    traded=np.bincount(inverse.ravel(),weights=np.abs(q))
    assert np.all(traded<=np.floor(part*med[ki,ji]))
    real=np.nan_to_num(vol[ki,ji])
    sfori=int(np.sum(traded>np.floor(part*real)))
    u,inv=np.unique(j,return_inverse=True)
    pos=np.zeros((n,len(u)))
    np.add.at(pos,(k+1,inv.ravel()),q)
    np.cumsum(pos,axis=0,out=pos)
    assert pos.min()>=0
    exp=np.sum(pos*op[:,u],axis=1)
    tot=pre+exp
    if div is not None:tot+=np.cumsum(np.sum(pos*div[:,u],axis=1))
    err=np.max(abs(tot-nav))
    assert err<1.e-6
    return dict(scarto_nav=err,esposizione_pct=np.mean(exp/nav)*100,cassa_min=pre.min(),oltre_cap=sfori,oltre_volume=int(np.sum(traded>real)),costi=fee.sum(),stop=f['stop'].sum(),ordini=len(f))
def salva(nome,rows):
    with open(out/f'{m}_{nome}.csv','w',newline='') as f:
        c=csv.DictWriter(f,fieldnames=rows[0]);c.writeheader();c.writerows(rows)
def run():
    plans=a.allplans(m,a.G)
    bm,tick=aggiungi(m,plans)
    days,ix,lookup,q,arrays,vol=a.market(m,plans)
    sim={'prenotata':prenotata(m,q,arrays,vol),'mediana':prenotata(m,q,arrays,arrays[5])}
    with open('prenotazione.csv') as f:
        ref={(x['gruppo'],x['scenario'],x['ramo']):x for x in csv.DictReader(f) if x['area']==m and float(x['limite'])==.02 and x['revisione']=='True'}
    assert len(ref)==186
    rows=[];mm=[];ris=[];scores={};full={};orders={}
    for g,(book,mo,first,keep) in plans.items():
        with np.load(f'W31/privato/distanze/{g}_I.npz') as z:dist=z[m][:,ix]
        for scenario in ['cap_rit','vol1']:
            c,lag,part,bp,slip=a.S[scenario]
            for execution,engine in sim.items():
                for name in ['BP','H','R','H_modoBP','M126']+(['ETF'] if g=='FULL' else []):
                    ids,w,mode,br,cp,shock=book[name]
                    if name!='ETF':assert keep[ids[w>0]].all()
                    x=lookup[ids]
                    if name=='ETF':
                        # Un solo acquisto (eventualmente parziale) alla prima apertura finanziabile.
                        idx=lookup[bm];op,_,pc,obs,_,med,_=arrays
                        n=np.floor(.95*10000/np.where(pc[:,idx]>0,pc[:,idx],np.inf))
                        valid=(pc[:,idx]>0)&(n>0)&(np.floor(med[:,idx]*part)>0)&obs[:,idx]&(op[:,idx]<=pc[:,idx]*1.02)
                        if execution=='prenotata':valid&=np.floor(vol[:,idx]*part)>0
                        k=np.flatnonzero(valid & (np.arange(len(days))>=lag))[0]
                        # Simula invii dall'inizio senza stop. Solo i mancati eseguiti attivano un nuovo tentativo.
                        y=np.zeros_like(w);y[k-lag:,0]=1.
                        v,f,lim=engine(m,x,y,mode,np.ones_like(dist),1.,0,mo[-1],lag,bp,slip,1,part,False)
                        assert len(f)==1 and f['day'][0]==k
                    else:
                        v,f,lim=engine(m,x,w,mode,dist,cp,0,mo[-1],lag,bp,slip,1,part,shock)
                    assert np.all(v>0)
                    key=dict(area=m,gruppo=g,scenario=scenario,cassa=execution,ramo=name)
                    audit=check(m,v,f,arrays,vol,part,bp)
                    if execution=='prenotata':
                        assert audit['oltre_cap']==0
                        if name in ('BP','H','R'):
                            old=ref[g,scenario,name]
                            assert int(old['ordini'])==len(f) and int(old['senza_cassa'])==lim[3]
                            delta=abs(v[-1]-float(old['finale']))
                            assert delta<1e-6
                            ris.append(dict(**key,scarto_finale=delta,ordini=len(f),limiti_cassa=lim[3]))
                    r=np.diff(np.log(v[mo]))*100
                    for i,z in enumerate(r):mm.append(dict(**key,mese=str(days[mo[i]])[:7],log_pct=z))
                    for periodo,start,end in [('intero',0,82),('fino2025',0,72),('dal2024',48,82),('dopo_avvio',int(np.searchsorted(mo,first)),82)]:
                        j=mo[start];l=mo[end]+1
                        if periodo=='dal2024':assert str(days[j])[:7]=='2024-01'
                        if periodo=='fino2025':assert str(days[l-1])[:7]=='2026-01'
                        rows.append(dict(**key,periodo=periodo,**a.metric(v[j:l],days[j:l]),**{k:v0 if periodo=='intero' else '' for k,v0 in audit.items()},rifiuti_cassa=lim[3] if periodo=='intero' else '',data_primo=str(days[f['day'][0]])[:10] if periodo=='intero' else ''))
                    tag='_'.join([g,scenario,execution,name])
                    ff=f.copy();ff['id']=ix[ff['id']]
                    scores[tag]=v;orders[tag]=ff
                    if g=='FULL':print(m,scenario,execution,name,round(rows[-4]['CAGR'],3),round(rows[-4]['MaxDD'],3),flush=True)
        if g in ('FULL','05B','10B','15B'):print(m,g,'OK',flush=True)
    salva('percorsi',rows);salva('mesi',mm);salva('replica',ris)
    np.savez_compressed(out/f'{m}_nav.npz',days=days,**scores)
    np.savez_compressed(out/f'{m}_ordini.npz',**orders)
    print(m,'terminato',len(rows),len(mm),len(ris),flush=True)
if __name__=='__main__':run()
