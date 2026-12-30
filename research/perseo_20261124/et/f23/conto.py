"""F23. Conti autonomi con stime congelate mensilmente e controlli F13 e F17."""
from rami import *
from apprendi import attendi
from collettivo import etichette,prepara_gruppo
from modelli import stato
from stima import valuta,scegli
assert __debug__
def metric(y,t):
    length=(t[-1]-t[0])/np.timedelta64(1,'D')/365.2425
    cagr=100*((y[-1]/y[0])**(1/length)-1)
    dd=100*(y/np.maximum.accumulate(y)-1).min();r=y[1:]/y[:-1]-1
    return dict(finale=y[-1],totale=100*(y[-1]/y[0]-1),CAGR=cagr,MaxDD=dd,Calmar=cagr/(-dd),
                Sortino=r.mean()*np.sqrt(252)/np.sqrt((np.minimum(0,r)**2).mean()))

actions={};holds={};NUOVE='HABCDE'
groups=etichette(m)
def run(g,s,name,b):
    diario=[];registri=[];att=[]
    kk=key(g,s,name,b);bp=S[s][2]
    ix=dict(H=0,A=1,B=2,C=3,D=5,E=5)[name]
    def decidi(z):
        t=month[int(z[0])]
        x0,st=stato(e,z,age,bp)
        feat=np.r_[x0,extra(z)[:-1]]
        v=valuta(feat,t,ix,model,target,x)
        q=scegli(st,v,model['se'][t],True) if name=='E' else scegli(st,v)
        registri.append((*z,q,*st[:6],*v,model['count'][t,2],*st[6:]))
        return q
    cfg=dict(**common,**scenario(s),decidi=decidi,attese=att,diario=diario)
    # A parità di ogni scelta lungo tutto il cammino, il motore deterministico produce gli stessi eseguiti.
    if g!='FULL':
        for prev in NUOVE[:NUOVE.index(name)][::-1]:
            k0=key(g,s,prev,b)
            registri.clear()
            if all(decidi((*row[:4].astype(int),*row[4:9]))==row[9] for row in actions[k0]):
                actions[kk]=np.array(registri,dtype=float).reshape(-1,24)
                holds[kk]=holds[k0];nav[kk]=nav[k0];orders[kk]=orders[k0]
                rec=next(r for r in reversed(stats) if r['chiave']==k0)
                stats.append(dict(rec,chiave=kk,regola=name))
                return
    registri.clear()
    y,o,logs,c=sim(*args,mo[b],mo[-1],**cfg)
    assert c['anticipati']==c['attese_dati']==c['nuovi_gap']==0 and logs[-1]<1e-6
    assert y[0]==10000 and y.min()>0 and (o['day']<mo[-1]).all()
    if name in NUOVE:
        actions[kk]=np.array(registri,dtype=float).reshape(-1,24)
        holds[kk]=np.array(att,dtype=int).reshape(-1,9)
        assert sum(z[3] for z in diario)==c['accorpate']
    if g=='FULL' and s=='c1' and not b:
        cfg.update(stati=None,diario=None,attese=None)
        for t in (24,36,47,48,60,72):
            cut=mo[t]
            y0,o0,*_=sim(*args,mo[b],cut,**cfg)
            np.testing.assert_array_equal(y0,y[:cut+1])
            np.testing.assert_array_equal(o0,o[o['day']<cut])
            controlli.append(dict(area=m,regola=name,termine=str(days[cut])[:10],saldi=len(y0),ordini=len(o0),errori=0))
    nav[kk]=y;orders[kk]=o
    rec=dict(area=m,chiave=kk,gruppo=g,periodo='lungo' if not b else 'breve',scenario=s,regola=name,**metric(y,days[mo[b]:]),
             ordini=len(o),costi=o['fee'].sum(),stop=int(o['stop'].sum()),oltre_due=c['extra_due'],aperti=logs[5],**{j:c[j] for j in ('proposte','ammissibili','rinviate','dimezzate','protette','fasce','accorpate','incroci')})
    for u,v,lab in [(0,36,'inizio'),(36,48,'nel2023'),(0,48,'fino2023'),(48,82,'dal2024'),(0,72,'fino2025'),(72,82,'nel2026')]:
        u=max(u,b)
        if u>=v:continue
        z=y[mo[u]-mo[b]:mo[v]-mo[b]+1];r=metric(z,days[mo[u]:mo[v]+1])
        rec[lab]=r['totale'] if lab in ('nel2023','nel2026') else r['CAGR']
        rec['DD_'+lab]=r['MaxDD']
    stats.append(rec)
    return y

with np.load(f'sim22/{m}_nav.npz') as prev,np.load(f'sim22/{m}_ordini.npz') as po:
    np.testing.assert_array_equal(prev['days'],days)
    ref=pd.read_csv(f'sim22/{m}_esiti.csv').set_index('chiave',drop=False)
    for g in G:
        args,common=contesto(g)
        extra=prepara_gruppo(g,e,groups)
        starts=[0,48] if g=='FULL' else [0]
        for name in 'Zg':
            for s in S:
                for b in starts:
                    kk=key(g,s,name,b);nav[kk]=prev[kk];orders[kk]=po[kk]
                    stats.append(ref.loc[kk].to_dict())
        for sc in ('c1','c2'):
            dest=U/f'{m}_{g}_{sc}_fit.npz';attendi(dest)
            with np.load(dest) as r:model=dict(r)
            x=model['x']
            with np.load(U/f'{m}_{g}_{sc}_rami.npz') as r:target=r['y']
            age=eta(nav[key(g,sc,'g')])
            for s in (sc,'s'+sc[-1]):
                for b in starts:
                    for name in NUOVE:run(g,s,name,b)
        info(g,len(stats))
assert len(stats)==len(nav)==len(orders)==128*(len(NUOVE)+2)
write('esiti',stats);write('tagli',controlli)
for name,archive in [('azioni',actions),('limiti',holds),('nav',dict(days=days,**nav)),('ordini',orders)]:
    np.savez_compressed(U/f'{m}_{name}.npz',**archive)
info('OK')
