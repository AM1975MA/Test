"""Dal work di F03. Argomenti directory piani, run F05, mercato. Solo simulazione ETF F06."""
import numpy as np,pandas as pd,sys,time
from pathlib import Path
from motore import prepara
assert __debug__
P,R=map(Path,sys.argv[1:3])
m=sys.argv[3]
assert m in ('TR','USA','EU')
start=time.time()
groups=['FULL']+[f'{j:02}{c}' for j in range(1,16) for c in 'AB']
scenarios={'c1':(1,.1,15,10),'c2':(2,.1,15,10),'s1':(1,.01,30,50),'s2':(2,.01,30,50)}
def info(*x):print(m,int(time.time()-start),*x,flush=True)
def write(tag,records):
    pd.DataFrame(records).to_csv(P/f'{m}_{tag}.csv',index=False,float_format='%.14g')
with np.load(P/f'{m}_piani.npz') as z:data=dict(z)
days,mo,ix,old=[data[k] for k in ('days','mo','ix','old')]
arrays=tuple(data[k] for k in ['op','lo','pc','ok','conf','med'])+(data['div'] if m=='TR' else None,)
sim=prepara(data,arrays,data['vol'])
meta='parziali manca_vendita stop_differiti blocchi_cassa coda_sedute coda_finale max_linee mancati_prezzo mancati_mediana parziali_o_ridotti riesami ignorati ridotti_cassa allarmi stop_dopo_movimento err_prenotazione'.split()
def metric(y,d):
    years=(d[-1]-d[0])/np.timedelta64(1,'D')/365.2425
    cagr=100*((y[-1]/y[0])**(1/years)-1);dd=100*(y/np.maximum.accumulate(y)-1).min();r=y[1:]/y[:-1]-1
    return dict(inizio=str(d[0])[:10],fine=str(d[-1])[:10],iniziale=y[0],finale=y[-1],totale=100*(y[-1]/y[0]-1),
                CAGR=cagr,MaxDD=dd,Calmar=cagr/(-dd),Sortino=r.mean()*np.sqrt(252)/np.sqrt((np.minimum(0,r)**2).mean()))
def plan(g,name,alt=False):
    pre=g+('' if name=='H' and not alt else '_'+name)+('_V' if alt else '')
    return tuple(data[pre+'_'+k] for k in ['ids','w','mode','br','cap','shock'])
def distanze(g):
    with np.load(f'W31/privato/distanze/{g}_I.npz') as z:return z[m][:,ix]
def execute(a,dist,begin,sc,var,end=82,ev=None):
    ids,w,mode,br,cp,shock=a
    assert (ids[w>0]<len(ix)).all()
    lag,part,bp,slip=scenarios[sc]
    b=dist if br.all() else np.where(br[:,None],dist,.055)
    return sim(m,ids,w,mode,b,cp,mo[begin],mo[end],lag,bp,slip,1,part,shock,metodo="C",variante=var,eventi=ev)
def record(period,g,sc,name,var,a,dist):
    key='_'.join([period,g,sc,name,var])
    begin=0 if period=='lungo' else 48
    ev=[] if g=='FULL' else None
    v,f,lim,diag=execute(a,dist,begin,sc,var,ev=ev)
    assert (v>0).all() and (f['day']>=mo[begin]).all() and (f['day']<mo[-1]).all()
    assert var=='C' or not diag['anticipati']
    if var in ('E','ED'):assert not diag['nuovi_gap']
    if var in ('D','ED'):assert not f['stop'].any()
    if g=='FULL':
        for k,j,s,b,c,d in ev:events.append((key,k,ix[j],s,b,c,d))
        if sc in ('c1','s2'):
            end=72 if sc=='c1' else 64
            v0,f0,*_=execute(a,dist,begin,sc,var,end)
            np.testing.assert_array_equal(v0,v[:len(v0)])
            np.testing.assert_array_equal(f0,f[f['day']<mo[end]])
            checks.append(dict(chiave=key,fine=days[mo[end]],saldi=len(v0),ordini=len(f0),errori=0))
    ff=f.copy();ff['id']=ix[ff['id']]
    if var=='C':
        np.testing.assert_array_equal(v,previous[key],err_msg=key)
        np.testing.assert_array_equal(ff,prior[key],err_msg=key)
    navs[key]=v;orders[key]=ff
    t=days[mo[begin]:]
    row=dict(chiave=key,area=m,gruppo=g,periodo=period,scenario=sc,ramo=name,metodo=var,**metric(v,t),ordini=len(f),costi=f['fee'].sum(),stop=int(f['stop'].sum()),**dict(zip(meta,lim,strict=True)),**diag)
    assert row['err_prenotazione']<1e-6
    for b,e,tag in [(48,82,'dal2024'),(begin,72,'fino2025'),(72,82,'nel2026')]:
        u=v[mo[b]-mo[begin]:mo[e]-mo[begin]+1]
        row[tag]=metric(u,days[mo[b]:mo[e]+1])['CAGR'] if tag!='nel2026' else 100*(u[-1]/u[0]-1)
    if var!='C':
        k0=key.rsplit('_',1)[0]+('_C' if var=='G' else '_G')
        diff=np.flatnonzero(navs[k0]!=v)
        row['primo_scarto']=str(t[diff[0]])[:10] if len(diff) else ''
        row['saldi_diversi']=len(diff)
    if var=='V':
        row['pesi_diversi']=int((abs(plan(g,name)[1]-a[1]).max(1)[mo[begin]:mo[-1]]>1e-10).sum())
    rows.append(row)
    if g=='FULL' and sc=='c1':info(key,round(row['CAGR'],2),round(row['MaxDD'],2))
    return v
def save(tag):
    write(tag,rows);write(tag+'tagli',checks)
    pd.DataFrame(events,columns=['chiave','giorno','id','evento','codice','livello','prezzo']).to_csv(P/f'{m}_{tag}eventi.csv',index=False,float_format='%.15g')
    for k,ar in [('nav',dict(days=days,**navs)),('ordini',orders)]:np.savez_compressed(P/f'{m}_{tag}{k}.npz',**ar)
navs={};orders={};rows=[];events=[];checks=[]
if __name__=='__main__':
    with np.load(R/f'{m}_nav.npz') as previous,np.load(R/f'{m}_ordini.npz') as prior:
        np.testing.assert_array_equal(previous['days'],days)
        for g in groups:
            dyn=distanze(g)
            for period,name in [('lungo','H')]+([('lungo','BP'),('breve','H'),('ponte','LIB')] if g=='FULL' else []):
                for sc in scenarios:
                    for var in ['C','G','E','D','ED','Q']+(['V'] if name!='LIB' else []):
                        record(period,g,sc,name,var,plan(g,name,var=='V'),old if name=='LIB' else dyn)
            if g=='FULL':write('anteprima',rows)
            info(g,len(rows))
    save('test')
    info('OK',len(rows))
