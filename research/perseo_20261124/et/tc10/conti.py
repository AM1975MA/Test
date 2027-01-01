"""TC10. Simulazioni c1,c2,s1,s2 con posizioni effettive e segnale di fine mese."""
from pathlib import Path
import numpy as np,pandas as pd,sys,inspect,zipfile,json,os
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0,'tc09')
import conto as tc
from common import bands
from criteri import S,eta
from previsione import P,R,salva,areas
assert __debug__
# Iniezione di due soli punti di lettura nel motore originale, su copia in memoria.
def motore(m):
    body=inspect.getsource(tc.markets)
    hook="""source=source.replace('            tar={}\\n            for i in (0,1):','            if context is not None:context.decisione(h,ids)\\n            tar={}\\n            for i in (0,1):')
    source=source.replace('            queue+=int(len(pending)>0);','            if context is not None:context.fine(k,pos,urgent,gates)\\n            queue+=int(len(pending)>0);')
    assert source.count('context.')==2
    env={'capital':10000.,'context':None}"""
    body=body.replace("env={'capital':10000.}",hook).replace('quote,run\n','quote,run,env\n')
    env=vars(tc).copy();exec(body,env)
    return env['markets'](m)
class Permanenza:
    def __init__(self,j,w,q,valid,ix,bm,cond,prot):
        self.j=j;self.w=w;self.q=q;self.valid=valid;self.ix=ix;self.bm=bm;self.cond=cond;self.prot=prot
        self.cache={};self.wait={};self.events=[];self.days=0
    def fine(self,k,pos,urgent,gates):
        self.cache[k]=set(pos)-set(urgent)-set(gates)
    def decisione(self,h,ids):
        if h<self.ix or h==0:return
        j=self.j;held=self.cache.get(h,set())
        if self.prot[h] or self.q[h,0]<=0:
            self.wait.clear();return
        for i in (0,1):
            old=int(j[h-1,i]);new=int(j[h,i]);ok=self.w[h,i]>0
            if old!=new:
                self.wait.pop(i,None)
                if ok and self.w[h-1,i]>0 and old in held and old not in j[h] and new not in j[h-1] and old!=self.bm:
                    a=self.valid.get((h,old));b=self.valid.get((h,new))
                    common=a is not None and b is not None
                    go=bool(common and (not self.cond or (a>0 and a>b)))
                    self.events.append([h,i,old,new,a,b,common,go])
                    if go:self.wait[i]=(old,new,h+5)
            if i in self.wait:
                orig,target,until=self.wait[i]
                if not ok or target!=new or h>=until or orig not in held or orig in j[h] or ids[h,1-i]==orig:
                    self.wait.pop(i)
                else:
                    ids[h,i]=orig;self.days+=1
def pct(r):return 100*np.expm1(r.sum()) if len(r) else np.nan
def calc(m):
    e,d,ix,names,j,w,q,run,env=motore(m)
    with np.load(f'p09/{m}_conti.npz') as z:base=dict(z)
    with zipfile.ZipFile(Path(sys.argv[1])/'Perseo_F13.zip') as ar:
        hl=pd.read_csv(ar.open('f13/rientri/mesi_forti.csv')).query("area==@m and regola=='H'").mese
    sig=pd.read_parquet(f'p09/{m}_segnali.parquet')
    assert (sig.adv>=1e6).all() and (sig.valido).all()
    lookup={(a.h,a.j):a.freq for a in sig.itertuples()}
    tops={h:u.sort_values(['freq','j'],ascending=[False,True]).j.to_list() for h,u in sig[sig.alto].groupby('h') if len(u)>=3}
    def pairs(off):
        a=j.copy();pc=j.copy()
        for h in range(ix+off,len(d)-2,21):
            if h not in tops:continue
            u=tops[h]
            for t in range(h,min(h+21,len(d))):
                pc[t]=np.where(w[t]>0,u[:2],j[t])
                if w[t,1]>0:a[t,1]=u[0] if u[0]!=j[t,0] else u[1]
        assert not np.any((a[:,0]==a[:,1])&(w[:,1]>0)) and np.array_equal(a[:,0],j[:,0])
        return a,pc
    estimates=pd.read_csv(P/'stime.csv',float_precision='round_trip').query("area==@m and mese>='2024-04' and obiettivo=='su10'")
    # Il segnale della vigilia per la prima apertura di aprile è già calcolato.
    # Per lag 2 la prima seduta usa ancora la decisione precedente, senza anticipi.
    month=d[np.minimum(np.arange(len(d))+1,len(d)-1)].strftime('%Y-%m')
    def mask(al):
        return np.isin(month,cur[al])&(np.arange(len(d))>=ix)
    cur=np.unique(month[ix:-2]);assert len(cur)==31
    def alarms(model='insieme',q='q40',lead=0):
        v=estimates[(estimates.modello==model)&(estimates.anticipo==lead)].sort_values('mese')
        assert np.array_equal(cur,v.mese)
        return (v.p>=v[q]).to_numpy()
    default=alarms()
    ctr={'C':default,'C20':alarms(q='q20'),'C60':alarms(q='q60'),'CF':alarms('forza'),'CR':alarms('rischio'),
           'C5':alarms(lead=5),'C10':alarms(lead=10)}
    # Supplemento esplicitamente post hoc dopo le diagnosi univariate TC10C.
    xx=pd.read_parquet(P/'caratteristiche.parquet').query("area==@m").set_index("data")
    u=estimates.query("modello=='insieme' and anticipo==0").sort_values("mese")
    xf=xx.loc[pd.to_datetime(u.stima)]
    vol=(xf.vol_rapida>=1).to_numpy();up=(xf.rialzi>0).to_numpy()
    ctr.update(V=vol,F=up,VF=(vol|up))
    gates={k:mask(v) for k,v in ctr.items()}
    zero=np.zeros(len(d),bool);gates.update(CA=gates['C'],CB=gates['C'],CFA=gates['CF'],CFB=gates['CF'],VA=gates['V'],FA=gates['F'],VFA=gates['VF'])
    a,pc=pairs(0)
    with np.load(f'p09/{m}_piani.npz') as z:np.testing.assert_array_equal(pc,z['PC'])
    rows=[];monthly=[];phases=[];placebo=[];errors=[];risks=[];log=[];store={'date':d.to_numpy(),'names':names,'A':a,'PC':pc,'Z':j,'w':w,**{'gate_'+k:v for k,v in gates.items()}}
    for start in [ix,0]:
        dates=d[start:];yr=dates[0].year;fx=tc.rates(m,dates);cap=round(10000*fx[0],2);store[f'fx{yr}']=fx
        mo=np.flatnonzero(~dates.to_period('M').duplicated());months=dates[mo[:-1]].strftime('%Y-%m')
        n=len(months);assert n in (31,82)
        zr=np.diff(np.log((base[f'{yr}_c1_Z']/fx)[mo]))
        strong=zr>=np.log(1.1);hmask=months.isin(hl);best=np.argsort(zr)[-3:]
        assert np.allclose(zr[-31:],np.log1p(estimates.query("modello=='insieme' and anticipo==0").sort_values('mese')['rendimento' if start else 'storico']))
        diff={}
        for sc in S:
            book={};ref=base[f'{yr}_{sc}_Z']/fx;ir=base[f'{yr}_{sc}_I150']/fx
            r0=np.diff(np.log(ref[mo]));r1=np.diff(np.log(ir[mo]))
            def sim(k,ap=a,pp=pc,custom=None,full=False):
                gate=gates.get(k,zero) if custom is None else custom
                ctx=None
                if k in ['B','CB','CFB','D']:
                    ctx=Permanenza(j,w,q['Z'],lookup,ix,int(e['bm']),k!='D',gate)
                    ids=j.copy()
                elif k in ['Z','I150']:ids=j
                else:
                    raw=ap if k in ['A','CA','CFA','VA','FA','VFA'] else pp
                    ids=np.where(gate[:,None],j,raw)
                env['context']=ctx
                y,o,logs,c=run(ids,sc,'I150' if k=='I150' else 'Z',start,cap)
                err,mc,ledger=tc.audit(e,o,start,y,sc,cap)
                v=y/fx;rr=np.diff(np.log(v[mo]))
                assert np.isclose(v[0],1e4) and np.isclose(np.exp(rr.sum())*1e4,v[-1])
                akey=dict(area=m,avvio=yr,scenario=sc,metodo=k)
                u=dict(**akey,saldo=v[-1],vsZ=v[-1]-ref[-1],vsI=v[-1]-ir[-1],ordinari=pct(rr[~strong]),forti=pct(rr[strong]),
                  n_forti=int(strong.sum()),sopra10=int((rr[strong]>=np.log(1.1)).sum()),preservati=int((rr[strong]>=r0[strong]-1e-10).sum()),
                  peggior_forte_pp=100*np.min(np.exp(rr[strong])-np.exp(r0[strong])) if strong.any() else np.nan,
                  top3=pct(rr[best]),H=pct(rr[hmask]),altriH=pct(rr[~hmask]),nH=hmask.sum(),
                  vant_ordinari_senza3=pct(np.sort((rr-r0)[~strong])[:-3]),vant_senza3=pct(np.sort(rr-r0)[:-3]),
                  dd=100*np.min(v/np.maximum.accumulate(v)-1),stallo=eta(v).max(),ordini=len(o),errore=err)
                if full:
                    key=f'{yr}_{sc}_{k}'
                    if k in ['Z','I150','PC']:
                        np.testing.assert_array_equal(y,base[key]);np.testing.assert_array_equal(o,base[key+'_ordini'])
                    if start==0 and k!='I150':np.testing.assert_array_equal(v[:ix+S[sc][0]+1],ref[:ix+S[sc][0]+1])
                    store[key]=y;store[key+'_ordini']=o;store[key+'_registro']=ledger
                    if ctx:
                        store[key+'_piano']=ids
                        for rec in ctx.events:log.append([m,yr,sc,k]+rec)
                    rows.append(dict(**u,**tc.metrics(v,dates),spese=(o['fee']/fx[o['day']-start]).sum(),stop=int(o['stop'].sum()),
                        cassa_min=mc,cambi_potenziali=len(ctx.events) if ctx else None,confrontabili=sum(x[-2] for x in ctx.events) if ctx else None,
                        rinvii=sum(x[-1] for x in ctx.events) if ctx else None,sedute_slot=ctx.days if ctx else None,
                        giorni_modificati=np.any(ids[start:]!=j[start:],axis=1).sum(),giorni_in_coda=logs[4]))
                    for t,z in enumerate(months):
                        monthly.append(dict(**akey,mese=z,Z10=int(strong[t]),H=int(hmask[t]),top3=int(t in best),r_pct=100*np.expm1(rr[t]),
                                        vsZ_pp=100*(np.exp(rr[t])-np.exp(r0[t])),vsI_pp=100*(np.exp(rr[t])-np.exp(r1[t])),nav_eur=v[mo[t+1]]))
                    if start==ix and k in ('A','B','C','CA','CB','CF','CFA','CFB'):
                        for nam,rf in [('Z',ref),('I150',ir)]:diff[sc,k,nam]=1e4*np.diff(np.log(v/rf))
                return u
            for k in ['Z','I150','PC','A','B','D',*gates]:
                book[k]=sim(k,full=True)
            print(m,yr,sc,'conti',flush=True)
            if not start:continue
            for off in range(21):
                ap,pp=pairs(off)
                for k in ['A','C','CA','CF','CFA']:
                    u=sim(k,ap,pp) if off else book[k]
                    phases.append(dict(**u,fase=off))
            if sc=='c1':
                for k in ['C','CA','CF','CFA']:
                    signal=default if k in ['C','CA'] else ctr['CF']
                    for rot in range(31):
                        u=sim(k,custom=mask(np.roll(signal,rot))) if rot else book[k]
                        placebo.append(dict(**u,scarto=rot))
            print(m,yr,sc,'fasi',flush=True)
        for L in [42,126]:
            if not diff:continue
            for (sc,k,ref),mu,lo,hi,pv,num in zip(diff,*bands(np.column_stack(list(diff.values())),L)):
                risks.append(dict(area=m,scenario=sc,metodo=k,rif=ref,blocco=L,pb_log_giorno=mu,inf=lo,sup=hi,p_max=pv,repliche=num))
    np.savez_compressed(P/(m+'_conti.npz'),**store)
    pd.DataFrame(log,columns='area avvio scenario metodo h slot uscente entrante continuita_out continuita_in confrontabile rinvio'.split()).to_csv(P/(m+'_decisioni.csv'),index=False)
    return rows,monthly,phases,placebo,risks
if __name__=='__main__':
    with ProcessPoolExecutor(max_workers=3) as pool:
        parts=list(pool.map(calc,areas))
    for k,data in zip(['conti','mesi','fasi','placebo','bande'],zip(*parts)):
        salva([row for a in data for row in a],k)
