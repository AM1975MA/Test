from metodi import *
from nucleo import confronti
def read(n,m,g):
    with np.load(pan/f'{n}_{g}_{m}.npz') as c:return c['v'],c['nomi'],c['mo'],c['dates']
def one(job):
    m,g=job
    u0,t,mo,d=read(40,m,g);days=pd.DatetimeIndex(d)
    VS=[];T=[];fams={};reg=[];sh=[];ps=[];mult=[];layer=[]
    for n in range(40,30,-1):
        vv,nn,yy,zz=read(n,m,g)
        assert np.array_equal(mo,yy) and np.array_equal(d,zz)
        start=len(T);T.extend([str(n)+'_'+tag for tag in nn]);VS.append(vv)
        fams['W'+str(n)]=np.arange(start,len(T))
    v=np.vstack(VS);names=np.array(T)
    assert len(set(names))==len(v)
    X=v[:,mo[1:]]/v[:,mo[:-1]]-1
    assert np.isfinite(X).all()
    fams['tutti']=np.arange(len(v))
    key={s:j for j,s in enumerate(t)}
    targets={k:key[k] for k in ['BP','RELATIVA','SOLO_E','QUALITA','LIBERA']}
    byhash={}
    for i,series in enumerate(v):
        h=sig(series)
        first=byhash.setdefault(h,i)
        reg.append([m,g,names[i],names[first],h,len(series),int((X[i]==0).sum())])
    distinct=np.array(list(byhash.values()))
    scores8,pc=cv(v[distinct],mo,8,True)
    scores10,_=cv(v[distinct],mo,10)
    locations={k:i for i,k in enumerate(distinct)}
    family_group={}
    for k,(active,ref) in confronti.items():
        subset=[key[l] for l in [ref,active,k+'_0',k+'_T',k+'_1']]
        family_group['L_'+k]=np.array(subset)
        for begin in (0,25):
            for mode,(a,b) in zip(['fissa','trasferita','ritarata'],[(active,ref),(k+'_T',k+'_0'),(k+'_1',k+'_0')]):
                met=metric(v[[key[a],key[b]],mo[begin]:],days[mo[begin]:])
                layer.append([m,g,82-begin,k,mode,a,b,*(met[0]-met[1])])
    for name,I in {**fams,**family_group}.items():
        loc={};remap=[]
        for i in I:
            representative=byhash[sig(v[i])]
            remap.append(loc.setdefault(representative,i))
        orig=np.array(list(loc.values()));idx=np.array([locations[i] for i in loc])
        A=X[orig];labels=names[orig]
        if len(A)<2:
            ps.append([m,g,name,'non_identificabile',8,'-',0,len(A),np.nan,np.nan,np.nan,np.nan,np.nan,np.nan])
            continue
        if name in fams:
            ix={k:np.flatnonzero(orig==loc.get(byhash[sig(v[j])],-1))[0] for k,j in targets.items() if byhash[sig(v[j])] in loc}
            for row in sharpe_adjust(A,labels,len(I),ix):
                sh.append([m,g,name,*row])
        for kind,nbl,s1,s2,dist in [('CSCV',8,scores8,None,0),('CPCV',8,pc[0],pc[1],pc[2])]+([('CSCV',10,scores10,None,0)] if name in ('tutti','W40') else []):
            for j,crit in enumerate(['Sharpe','economico']):
                a=s1[j][:,idx];b=a[::-1] if s2 is None else s2[j][:,idx]
                ps.append([m,g,name,kind,nbl,crit,*pbo(a,b),dist])
        if name in ('tutti','W40'):
            for ctrl in ['BP','RELATIVA','SOLO_E']:
                for L in (3,6,12):mult.append([m,g,name,ctrl,L,*test_spa(A,X[key[ctrl]],labels,L)])
    return reg,sh,ps,mult,layer
def main():
    if len(sys.argv)>1:
        y=one(pairs[0]);print(list(map(len,y)),y[3][-9:]);return
    reports=par(one)
    desc=[('registro','area gruppo metodo primo_equivalente sha256_NAV aperture mesi_zero'),
      ('sharpe','area gruppo famiglia mesi criterio metodo nominali distinti N_eff SR_annuo sd_SR_mese cut_eff cut_dist cut_nom PSR DSR_eff DSR_dist DSR_nom PSR_HAC DSR_eff_HAC DSR_dist_HAC DSR_nom_HAC'),
      ('pbo','area gruppo famiglia schema blocchi criterio combinazioni n sotto pari rango_medio vincitori_pari perdita distanza_min'),
      ('multipli','area gruppo famiglia base L n migliore_media pb_mese RC migliore_standardizzato t SPA'),
      ('effetti','area gruppo mesi domanda impostazioni nuovo confronto CAGR maxDD Calmar Sortino')]
    for j,(out,cols) in enumerate(desc):save([row for result in reports for row in result[j]],out,cols)
    d=pd.read_csv(Q/'effetti.csv')
    rows=[]
    for (m,t,k),table in d.groupby(['area','mesi','domanda']):
        x=table.pivot(index='gruppo',columns='impostazioni',values=['CAGR','maxDD','Calmar','Sortino'])
        both={};worse={}
        for typ in ['fissa','trasferita','ritarata']:
            a=x.xs(typ,axis=1,level=1);f=a.loc['FULL'];b=a.drop(index='FULL')
            both[typ]=(b[['Calmar','Sortino']]>1e-9).all(axis=1)
            worse[typ]=(b[['Calmar','Sortino']]< -1e-9).all(axis=1)
            rows.append([m,t,k,typ,*f,*b.median(),both[typ].sum(),worse[typ].sum(),(both[typ]&worse['fissa']).sum(),(worse[typ]&both['fissa']).sum()])
    save(rows,'layer','area mesi domanda impostazioni CAGR maxDD Calmar Sortino med_CAGR med_maxDD med_Calmar med_Sortino migliorano peggiorano da_peggio da_meglio')
if __name__=='__main__':main()
