"""ETF-PR1 — ricontrollo descrittivo di tabelle archiviate. Eseguire senza -O."""
from pathlib import Path
import math, hashlib, sys, json
import pandas as pd

assert __debug__
root=Path(__file__).resolve().parent
src=root/'in'
out=root/'out'
out.mkdir(exist_ok=True)
manifest=json.loads((root/'fonti.json').read_text())
def read(name):
    if len(sys.argv)>1:
        f=Path(sys.argv[1])/manifest[name]['path']
        b=f.read_bytes()
        if name=='mon':
            b=('\n'.join(l for i,l in enumerate(b.decode().strip().split('\n'))
                           if not i or l.split(',')[2]=='Z')+'\n').encode()
    else:
        b=(src/(name+'.csv')).read_bytes()
    assert hashlib.sha256(b).hexdigest()==manifest[name]['sha256'],name
    from io import BytesIO
    return pd.read_csv(BytesIO(b))
def write(name,rows):
    pd.DataFrame(rows).to_csv(out/(name+'.csv'),index=False,float_format='%.10g')
def filt(df,**kw):
    for k,v in kw.items():
        df=df.loc[df[k]==v]
    return df
def one(df,**kw):
    part=filt(df,**kw)
    assert len(part)==1,(kw,len(part))
    return part.iloc[0]
def eq(a,b,tol=2e-6): assert abs(a-b)<tol,(a,b)
def log(r):return 100*math.log1p(r/100)
def ret(x):return 100*math.expm1(x/100)
def compound(x):return ret(sum(log(r) for r in x))
def split(v):
    assert set(['intero','forti','altri69','ord22'])<=v.keys()
    eq(v['intero'],v['forti']+v['altri69'])
    return {**v,'restanti47':v['altri69']-v['ord22']}
areas=['TR','USA','EU']
scens=['c1','c2','s1','s2']
co=filt(read('co'),gruppo='FULL')
se=read('se')
def ctl(a='TR',sc='c1',m='Z'):return one(co,area=a,scenario=sc,modello=m)
periods=['intero','forti','altri69','ord22','triennio']
def net(r):return split({p:log(r[p]) for p in periods})

# A. Partizione disgiunta dei calendari di G7. Per i saldi si compongono i fattori.
d=read('g9d')
f=read('g9f')
rows=[]
for sc in ['c1','c2']:
    z=ctl(sc=sc)
    bench=ctl(sc=sc,m='I')
    full=net(z)
    i=net(bench)
    dyn={k:net(one(d,area='TR',scenario=sc,modello='Z',oneri=k,gruppo='FULL')) for k in
         ['base','senza_oneri','solo_variabile','variabile_meta']}
    s=filt(se,area='TR',modello='Z',scenario=sc).set_index('periodo')
    comp=['giorno','notte','dividendi','incerto','scarto','costi']
    seg={k:split(s[k].to_dict()) for k in comp+['attivi','indice']}
    eq(10000*(1+z.intero/100),z.finale)
    for p,L in full.items():
        eq(L,dyn['base'][p])
        eq(sum(seg[k][p] for k in comp),L)
        eq(seg['attivi'][p]+seg['indice'][p],L)
        if p in ['intero','ord22','forti','triennio']:
            eq(one(f,area='TR',modello='Z',scenario=sc,periodo=p).netto,ret(L))
        rows.append(dict(sc=sc,periodo=p,Z_pct=ret(L),I_pct=ret(i[p]),Z_meno_I_pp=ret(L)-ret(i[p]),
            Z_log=L,I_log=i[p],delta_log=L-i[p],**{k+'_log':v[p] for k,v in seg.items()},
            Z_solo_variabile_pct=ret(dyn['solo_variabile'][p]),Z_variabile_meta_pct=ret(dyn['variabile_meta'][p]),
            Z_senza_oneri_pct=ret(dyn['senza_oneri'][p]),delta_senza_oneri_vs_I_pp=ret(dyn['senza_oneri'][p])-ret(i[p])))
    print(sc,'quota log dei 13',100*full['forti']/full['intero'],'relativa a I',100*(full['forti']-i['forti'])/(full['intero']-i['intero']))
write('finestre',rows)
po=read('po')
for r in filt(po,area='TR',gruppo='FULL',scenario='c1',periodo='intero').itertuples():
    a,b=r.confronto.split('_')
    eq(r.tot,100*math.log(ctl(m=b).finale/ctl(m=a).finale));eq(r.nomi,0)
m=read('mon')
rows=[]
for sc in scens:
    sub=filt(m,area='TR',sc=sc,regola='Z').sort_values('mese')
    assert list(sub.mese)==list(pd.period_range('2022-01','2024-12',freq='M').astype(str))
    assert list(sub[sub.picco].mese)==['2022-07','2023-12','2024-09','2024-11']
    for key,v in [('2022',sub[:12]),('2023',sub[12:24]),('2024',sub[24:]),('biennio',sub[:24]),('triennio',sub)]:
        reg=v[~v.picco]
        eq(log(compound(v.r)),log(compound(reg.r))+log(compound(v[v.picco].r)))
        if key=='biennio':eq(compound(reg.r),ctl(sc=sc).ord22)
        if key=='triennio':eq(compound(v.r),ctl(sc=sc).triennio)
        rows.append(dict(sc=sc,periodo=key,tot_pct=compound(v.r),ordinari=len(reg),ordinari_pct=compound(reg.r),
             picchi_pct=compound(v[v.picco].r),negativi_ord=(reg.r<0).sum(),minimo_ord=reg.loc[reg.r.idxmin(),'mese'],
             minimo_pct=reg.r.min(),ord_senza_minimo_pct=compound(reg.drop(reg.r.idxmin()).r)))
write('anni',rows)

# B. Vincolo di volume separato dagli oneri e dal ritardo.
cp=filt(read('cp'),modello='Z',tipo='entrambi')
si=filt(read('si'),modello='Z',gruppo='FULL')
ac=filt(read('g9c'),gruppo='FULL')
h2=read('h2p')
h2c=read('h2c')
h3=read('h3c')
rows=[];langs=[]
for a in areas:
    for delay in (1,2):
        sc='c'+str(delay)
        vol='v'+str(delay)
        stress='s'+str(delay)
        r=ctl(a,sc)
        v=one(cp,area=a,ritardo=delay,limite=1.)
        st=ctl(a,stress)
        eq(one(cp,area=a,ritardo=delay,limite=10.).finale,r.finale)
        for key,x in [(sc,r),(vol,v),(stress,st)]:
            q=one(ac,area=a,scenario=key,modello='Z')
            for col in ['finale','forti','altri69','ord22']:eq(q[col],x[col])
        p=one(h2,area=a,modello='Z',scenario=sc,prova='P',avvio='inizio_libero')
        eq(p.controllo,r.finale,.001)
        eq(one(h2c,area=a,modello='Z',scenario=sc,prova='G7').finale,r.finale,.001)
        rows.append(dict(area=a,ritardo=delay,base=r.finale,cap_1=v.finale,stress=st.finale,
            delta_cap_pct=100*(v.finale/r.finale-1),delta_costi_su_1_pct=100*(st.finale/v.finale-1),
            delta_rit_base_pct=100*(r.finale/ctl(a).finale-1),
            ord22_base=r.ord22,ord22_cap=v.ord22,ord22_stress=st.ord22,
            saldo_P=p.saldo,delta_P_pct=p.delta_pct,incomplete_base=p.uscite_base,incomplete_P=p.uscite))
        sub=filt(si,area=a,scenario=sc)
        decomp=split if a=="TR" else dict
        sides={k:decomp(sub[sub.lato==k].set_index('periodo').perdita_log.to_dict()) for k in ['acquisto','vendita','totale']}
        for period,total in sides['totale'].items():
            buy=sides['acquisto'][period]
            sell=sides['vendita'][period]
            eq(total,buy+sell)
            eq(total,net(r)[period]-net(one(ac,area=a,scenario=vol,modello='Z'))[period])
            extra={}
            if period!='restanti47':
                for side in sides:
                    extra[side+'_senza3_log']=one(sub,lato=side,periodo=period).senza3
            langs.append(dict(area=a,sc=sc,periodo=period,acq_log=buy,vend_log=sell,tot_log=total,**extra))
z3=one(h3,serie='TR_Z_c1_G7')
eq(z3.totale_pb,10000*z3.costo_totale/z3.base_venduto)
print('HTR3 extra e senza beneficio maggiore',z3.extra,z3.extra-z3.migliore)
write('vincoli',rows)
write('lati',langs)

# C. Confronti rispetto a Z sullo stesso calendario. La F qui è sempre G9-F.
meta=read('g9m')
conf=read('g92')
cases=['c1','c2','v1','v2','s1','s2']
rows=[]; subrows=[]
for a in areas:
    for sc in cases:
        candidates={m:one(ac,area=a,scenario=sc,modello=m) for m in ['Z','RQ','G9','F']}
        if sc in scens:
            candidates.update({m:ctl(a,sc,m) for m in ['I','H','I150','B']})
        else:
            for m in ['I','I150','B']:
                q=one(read('cp'),area=a,modello=m,ritardo=int(sc[1]),tipo='entrambi',limite=1.)
                q['intero']=q.finale/100-100
                candidates[m]=q
        z=candidates['Z']
        for key,x in candidates.items():
            n=net(x); diff=n['restanti47']-net(z)['restanti47']
            tag={'F':'G9-F','B':'G6B','RQ':'G8-RQ'}.get(key,key)
            rows.append(dict(area=a,sc=sc,mod=tag,saldo=x.finale,delta_saldo_pct=100*(x.finale/z.finale-1),
                forti=x.forti,ord22=x.ord22,restanti47=ret(n['restanti47']),altri69=x.altri69,delta47_log=diff,
                delta22_log=n['ord22']-net(z)['ord22'],delta13_log=n['forti']-net(z)['forti'],
                delta_stallo=x.stallo-z.stallo,calo=x.calo,
                quattro=int(x.finale>z.finale and x.ord22>z.ord22 and x.forti>=z.forti and x.stallo<z.stallo)))
            if key in ['F','RQ']:
                u=one(meta,area=a,scenario=sc,modello=key)
                assert 0<=u.tutti<=min(u.positivi,u.pos22,u.pos13,u.meno_stallo)<=30
                subrows.append(dict(area=a,sc=sc,mod=tag,piu_saldo=u.positivi,meglio22=u.pos22,almeno13=u.pos13,
                    meno_stallo=u.meno_stallo,tutti=u.tutti,coppie=u.coppie))
        assert not filt(conf,area=a,scenario=sc).empty
write('confronti',rows)
write('sottocataloghi',subrows)

# D. Contabilità su percorsi osservati. Le due letture sono alternative.
rows=[]
for a in areas:
    for sc in ['c1','c2']:
        cols=comp+['attivi','indice','totale']
        def attribution(m):
            tab=filt(se,area=a,scenario=sc,modello=m).set_index('periodo')
            return {k:split(tab[k].to_dict()) for k in cols}
        ref=attribution('Z')
        for m in ['I150','B']:
            dat=attribution(m)
            for p in dat['totale']:
                delta={k:dat[k][p]-ref[k][p] for k in cols}
                eq(delta['totale'],delta['attivi']+delta['indice'])
                eq(delta['totale'],sum(delta[k] for k in comp))
                eq(delta['totale'],net(ctl(a,sc,m))[p]-net(ctl(a,sc))[p])
                rows.append(dict(area=a,sc=sc,mod='G6B' if m=='B' else m,periodo=p,**delta))
write('attribuzione_log',rows)
