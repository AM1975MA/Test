from core import *
from sim import CHOICES
import json
PERIODS={'2022-24':('2022-01','2025-01'),'2020-26':('2020-01','2026-11'),'2025-26':('2025-01','2026-11'),'2022-23':('2022-01','2024-01'),'2024':('2024-01','2025-01')}
pairs=[('R','F'),('R','M'),('R','U'),('R','Z'),('R','I150'),('R2','F2'),('R2','Z')]
def pct(log):
    return 100*np.expm1(log.sum()) if len(log) else np.nan
def draw(a):return 100*(a/np.maximum.accumulate(a)-1).min()
def measure(a,mo,ss,stop,tag,hmask,fx):
    y=a['v'];r=np.diff(np.log(y[mo]));o=a['o'];v=a['on']
    assert np.isclose(y[0],10000) and np.isclose(y[-1],1e4*np.exp(r.sum()))
    vm=np.add.reduceat(v.astype(int),mo)[:-1]>0
    d=a['diff'];dm=np.add.reduceat(d.astype(int),mo)[:-1]>0
    ell=o['day'];fees=o['fee']/fx[ell]
    a.update(r=r,months_on=vm,months_diff=dm)
    return dict(**tag,inizio=y[0],saldo=y[-1],rendimento=pct(r),dd=draw(y),stallo=tc.eta(y).max(),ordini=len(o),costi=fees.sum(),
        n_H=hmask.sum(),H_pct=pct(r[hmask]),altri_H=pct(r[~hmask]),mesi_attivi=vm.sum(),mesi_diversi=dm.sum(),giorni_attivi=v[:-1].sum())
def account(f,k):
    return {col:f[k+'_'+col] for col in ('v','o','on','diff')}
def prepare(m):
    with np.load(f'p09/{m}_piani.npz') as plan,np.load(f'p09/{m}_conti.npz') as ref:
        dt=pd.DatetimeIndex(plan['date']);fx=ref['fx2020']
    mo=np.flatnonzero(~dt.to_period('M').duplicated());months=dt[mo[:-1]].strftime('%Y-%m').to_numpy()
    hs=pd.read_csv('data/f13/rientri/mesi_forti.csv').query("area==@m and regola=='H'")
    H=np.isin(months,hs.mese)
    assert mo[-1]==len(dt)-1 and len(months)==82
    return dt,fx,mo,months,H
def calculations():
    totals=[];monthly=[];full=[];stats=[];bench=[];phase=[];checks=[];ci=[];actual=[]
    for m in ['TR','USA','EU']:
        dt,fx,mo,months,H=prepare(m)
        periods={tag:(months>=a)&(months<b) for tag,(a,b) in PERIODS.items()}
        lohi={per:(mo[np.flatnonzero(ix)[0]],mo[np.flatnonzero(ix)[-1]+1]) for per,ix in periods.items()}
        zbase={}
        for sc in tc.S:
            with np.load(P/f'{m}_X7_5_{sc}_00.npz') as f:
                zbase[sc]={k:account(f,k) for k in ['Z','I150']}
        peaks=np.diff(np.log(zbase['c1']['Z']['v'][mo]))>=np.log(1.10)
        time=np.arange(len(dt))
        for group in ['X7']+({'TR':['X8T'],'EU':['X8EU']}.get(m,[])):
            allstats={}
            keys=CHOICES+(['A','B','C','D'] if group=='X7' else [])+['Z','I150']
            for h in (5,21):
                for sc in tc.S:
                    dif={};snaps={};bydate={}
                    for ph in range(h):
                        base=dict(area=m,gruppo=group,H=h,scenario=sc,fase=ph)
                        with np.load(P/f'{m}_{group}_{h}_{sc}_{ph:02}.npz') as f:
                            g={k:account(f,k) for k in keys[:-2]}
                        g.update(zbase[sc])
                        for k,a in g.items():
                            tag=dict(**base,metodo=k)
                            record=measure(a,mo,0,0,tag,H,fx)
                            if ph==0:
                                full.append(record)
                                if group=='X7' and sc=='c1' and k=='R':
                                    req=dict(returns=(a['v'][1:]/a['v'][:-1]-1).tolist(),periods_per_year=252,mar=0,benchmark_sharpe=0)
                                    (P/f'tc_{m}_{h}.json').write_text(json.dumps(req,separators=(',',':'),allow_nan=False))
                            if sc=='c1':
                                bydate.setdefault(k,[]).append(a['r'])
                        if sc=='c1':
                            for k,ref in pairs:
                                dif.setdefault((k,ref),[]).append(1e4*np.diff(np.log(g[k]['v']/g[ref]['v'])))
                        for per,sel in periods.items():
                            start,end=lohi[per];span=slice(start,end+1)
                            strong=sel&peaks;ordinary=sel&~peaks;hist=sel&H
                            rz=g['Z']['r'];rf=g['F']['r'];peakf=sel&(rf>=np.log(1.1))
                            top=np.flatnonzero(sel)[np.argsort(rz[sel])[-3:]]
                            baseline=draw(g['Z']['v'][span])
                            vr={k:pct(a['r'][sel]) for k,a in g.items()}
                            for k,a in g.items():
                                r=a['r'];y=a['v'];v=y[span]
                                p=pct(r[sel]);dd=draw(v);d=r-rz
                                flag=a['months_on'];change=a['months_diff']
                                if k in ['Z','I150']:flag=np.zeros(len(r),bool);change=flag
                                diff_dates=sel&change;active=sel&flag
                                relevant=strong&flag;ng=active.sum()
                                plus=np.sort(d[sel]);plus=plus.sum()-np.maximum(plus[-3:],0.).sum()
                                o=a['o'];mask=(o['day']>=start)&(o['day']<end)
                                cost=(o['fee'][mask]/fx[o['day'][mask]]).sum()
                                sign=1e-10
                                win=(vr[k]>vr['Z']+1e-8 and d[ordinary].sum()>sign and (d[strong]>=-sign).all() and dd>=baseline-1e-8 and (change&sel).any())
                                tick=np.flatnonzero(a['on'][start:end]) if k not in ['Z','I150'] else np.array([])
                                # Confronto fino al termine del periodo, dal primo giorno con peso attivo.
                                left=start+tick[0] if len(tick) else None
                                phase.append(dict(**base,metodo=k,periodo=per,mesi=sel.sum(),attivi=ng,diversi=diff_dates.sum(),
                                    data_attiva=str(dt[left].date()) if left is not None else '',inizio=v[0],saldo=v[-1],r=p,dd=dd,stallo=tc.eta(v).max(),ordini=mask.sum(),costi=cost,
                                    dal_primo=100*(v[-1]/y[left]-1) if left is not None else np.nan,
                                    dal_primo_Z=100*(g['Z']['v'][end]/g['Z']['v'][left]-1) if left is not None else np.nan,
                                    soli_attivi=pct(r[active]),attivi_Z=pct(rz[active]),
                                    ord=pct(r[ordinary]),n_forti=strong.sum(),n_forti_attivi=relevant.sum(),forti=pct(r[strong]),persi=((d<-sign)&strong).sum(),
                                    sotto10=((r<np.log(1.1)-sign)&strong).sum(),nH=hist.sum(),H_pct=pct(r[hist]),altri_H=pct(r[sel&~hist]),persi_H=((d<-sign)&hist).sum(),
                                    nF=peakf.sum(),forti_F=pct(r[peakf]),persi_F=((r<rf-sign)&peakf).sum(),top3=pct(r[top]),vs_Z=p-vr['Z'],vs_I=p-vr['I150'],
                                    vs_F=p-vr['F'],vs_M=p-vr['M'],vs_U=p-vr['U'],vs_F2=p-vr['F2'],vs_A=p-vr.get('A',np.nan),
                                    ord_vs_Z=pct(r[ordinary])-pct(rz[ordinary]),rel_senza3=100*np.expm1(plus),
                                    stretto=int(win) if relevant.any() else np.nan))
                        if sc=='c1' and ph==0:
                            for k,a in g.items():
                                for j,month in enumerate(months):
                                    monthly.append(dict(**base,metodo=k,mese=month,forte=int(peaks[j]),storico=int(H[j]),netto=100*np.expm1(a['r'][j]),
                                       vsZ=100*(np.exp(a['r'][j])-np.exp(g['Z']['r'][j])),attivo=int(a['months_on'][j]) if k not in ['Z','I150'] else 0))
                    if sc=='c1':
                        for k,ar in dif.items():allstats[(h,*k)]=np.mean(ar,axis=0)
                        for k,ar in bydate.items():
                            b=100*np.expm1(np.stack(ar));z=100*np.expm1(g['Z']['r'])
                            for j,month in enumerate(months):
                                actual.append(dict(area=m,gruppo=group,H=h,metodo=k,mese=month,forte=int(peaks[j]),storico=int(H[j]),
                                    Z=z[j],mediana=np.median(b[:,j]),minimo=np.min(b[:,j]),massimo=np.max(b[:,j]),fasi_peggiori=(b[:,j]<z[j]-1e-8).sum()))
            # Un'unica famiglia su due durate e due periodi. I vuoti consentono il confronto sul calendario intero.
            z=[];labels=[]
            for (hor,k,ref),a in allstats.items():
                for per in ['2022-24','2020-26']:
                    b=np.full_like(a,np.nan);lo,hi=lohi[per];b[lo:hi]=a[lo:hi]
                    z.append(b);labels.append(dict(area=m,gruppo=group,H=hor,metodo=k,rif=ref,periodo=per,n=hi-lo))
            for block in (42,126):
                out=tc.bands(np.stack(z,axis=1),block)
                for tag,a,lo,hi,p,n in zip(labels,*out):
                    ci.append(dict(**tag,blocco=block,pb_log_giorno=a,inf=lo,sup=hi,p_max=p,rep=n))
        print(m,'ok',flush=True)
    ph=pd.DataFrame(phase)
    ph.to_parquet(P/'esiti_fasi.parquet',index=False)
    by=['area','gruppo','H','scenario','metodo','periodo']
    vals=['attivi','diversi','r','dd','stallo','ordini','costi','dal_primo','dal_primo_Z','soli_attivi','attivi_Z','ord','n_forti','n_forti_attivi','forti','persi','sotto10','nH','H_pct','altri_H','persi_H','nF','forti_F','persi_F','top3','vs_Z','vs_I','vs_F','vs_M','vs_U','vs_F2','vs_A','ord_vs_Z','rel_senza3']
    b=ph.groupby(by,sort=False);s=b[vals].median()
    for col in ['vs_Z','vs_I','vs_F','vs_M','vs_F2','vs_A','ord_vs_Z','rel_senza3']:
        s['vittorie_'+col]=(ph[col]>1e-8).groupby([ph[i] for i in by],sort=False).sum()
    s['min_r']=b.r.min();s['max_r']=b.r.max()
    s['n_test']=b.stretto.count();s['successi']=b.stretto.sum(min_count=1)
    s['peggiora_forti']=(ph.persi>0).groupby([ph[i] for i in by],sort=False).sum()
    s['fasi']=b.r.count()
    s=s.reset_index()
    assert (s.fasi==s.H).all()
    for name,val in [('mediane',s),('bande',ci),('fase0',full),('mensili',monthly),('mesi_fasi',actual)]:
        save(val,name)
    a=pd.concat([pd.read_csv(x) for x in sorted(P.glob('ledger*.csv'))])
    assert len(a)==24+26*4*(11*3+7*2)
    save(a.groupby(['area','gruppo','scenario']).agg(conti=('ordini','size'),distinti=('impronta','nunique'),scarto_massimo=('errore','max'),cassa_min=('cassa_min','min'),code_massime=('in_coda','max')).reset_index(),'controlli')
if __name__=='__main__':calculations()
