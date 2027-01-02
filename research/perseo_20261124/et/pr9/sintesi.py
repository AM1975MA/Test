"""Stessa ripartizione retrospettiva PR5 per tutti i conti. Misure per TR intero."""
from casi import *
extra=['monte_'+t for t in ['intero','chip','cina_tech','blockchain']]
def main():
    g=np.load(P/'storico.npz')
    days=g['days'].astype('datetime64[M]').astype(str);mo=g['mo']
    bs=pd.read_csv(R/'priv6/mesi.csv').iloc[:82].blocco.to_numpy()
    assert [sum(bs==s) for s in [22,47,13]]==[22,47,13]
    u=labels();full=ref();assert len(info(u))==3
    rows=[];rev=[];tm=[]
    def add(key,l,y,o):
        assert len(y)==1742 and y[0]==10000 and y.min()>0
        r=np.diff(np.log(y[mo]));a,b,c=[100*np.expm1(r[bs==s].sum()) for s in [22,47,13]]
        assert abs(10000*np.prod(1+np.array([a,b,c])/100)-y[-1])<1e-6
        base=g['y'+l]
        ix=np.flatnonzero(abs(y-base)>0.00001)
        row=dict(prova=key,ritardo=int(l),saldo=y[-1],scarto=y[-1]-base[-1],r22=a,r47=b,r13=c,dd=100*(y/np.maximum.accumulate(y)-1).min(),ordini=len(o),primo_scarto=str(g['days'][ix[0]])[:10] if len(ix) else '')
        if key.startswith('salta_'):
            row['data']=key[6:];row['vantaggio_revisione']=-row['scarto'];rev.append(row)
        else:rows.append(row)
    keys=sorted(p.stem for p in P.glob('salta_*.npz'));assert len(keys)==23
    for key in cases+extra+keys:
        x=np.load(P/(key+'.npz'))
        for f in ['days','mo']:np.testing.assert_equal(g[f],x[f])
        if key=='inverso':
            for f in ['j','w','q','o2','o1','o0','y2','y1','y0']:np.testing.assert_equal(g[f],x[f])
        if key=='no_div':
            ix=np.flatnonzero((x['Z']!=g['Z']).any(1));assert len(ix)==23 and (days[ix]=='2024-07').all()
        for l in '210':
            y,o=x['y'+l],x['o'+l]
            assert x['keep'][o['id']].all()
            add(key,l,y,o)
        if key in keys:continue
        plan=np.where((x['w']>0)&(x['q'][:,0,None]>0),x['j'],-1)
        if key=='storico':np.testing.assert_equal(full,plan)
        for theme,m,t,s,pat in eventi:
            src=ids(u,t);idx=np.flatnonzero((days==m)&(full==src).any(1))
            same=np.isin(plan,np.flatnonzero(campo(u,pat))).any(1);sim=(plan==ids(u,s)).any(1)
            tm.append(dict(prova=key,tema=theme,mese=m,giorni=len(idx),originale=int((plan[idx]==src).any(1).sum()),primo=int(same[idx[0]]),stesso_tema=int(same[idx].sum()),sostituto=int(sim[idx].sum()),mese_intero=int(same[days==m].sum())))
    for l in '210':
        for name,f,tag,suf in [('cassa_PR7','incroci','FULL_'+l+'_meno3','_o'),('sostituti_PR7','proxy','FULL_tolti'+l,'o')]:
            z=np.load(R/'priv7'/(f+'.npz'))
            assert not np.isin(z[tag+suf]['id'],info(u)).any()
            add(name,l,z[tag],z[tag+suf])
    save(rows,'confronto');save(rev,'revisioni');save(tm,'temi')
    for l in (2,1,0):
        v=pd.DataFrame(rev).query('ritardo==@l')
        print(l,np.sign(v.vantaggio_revisione.round(2)).value_counts().to_dict())
    print(pd.DataFrame(rows).query('ritardo==2').round(2).to_string(index=False))
if __name__=='__main__':main()
