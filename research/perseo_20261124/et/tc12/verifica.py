from rientri import *
folder=P/'richieste';folder.mkdir(exist_ok=True)
def prepare():
    keys={}
    for m in areas:
        with np.load(P/f'{m}_conti.npz') as z:
            seen={}
            for sc in S:
                for k,g in [('Z','-'),('I150','-')]+[(focus[m],a) for a in core]:
                    name=sc+'_'+k+'_'+g
                    v=z[name];ret=v[1:]/v[:-1]-1
                    data=json.dumps(dict(returns=ret.tolist(),periods_per_year=252,mar=0,benchmark_sharpe=0),allow_nan=False)
                    sha=hashlib.sha256(data.encode()).hexdigest();code=seen.setdefault(sha,str(len(keys)).zfill(3))
                    (folder/(code+'.json')).write_text(data)
                    keys[m,sc,k,g]=(sha,code,v,ret)
    return keys
def verify():
    keys=prepare()
    if 'prepara' in sys.argv:return
    got=json.loads((P/'risposte.json').read_text());out=[]
    for (m,sc,k,g),(sha,code,v,ret) in keys.items():
        a=got[code];assert a['n']==len(ret)
        ex=np.array([(v[-1]/v[0])**(252/len(ret))-1,min(v/np.maximum.accumulate(v)-1),ret.std(ddof=1)*np.sqrt(252),ret.mean()/ret.std(ddof=1)*np.sqrt(252)])
        calc=np.array([a[n] for n in ('annualized_return','max_drawdown','annualized_volatility','sharpe_annualized_naive')])
        err=max(abs(calc-ex));assert err<1e-9
        out.append(dict(area=m,scenario=sc,ingresso=k,rientro=g,id=code,n=len(ret),ann252=calc[0],dd=calc[1],vol=calc[2],sharpe=calc[3],errore_max=err,sha256=sha))
    save(out,'tradingcalc')
    a=join('conti');f=join('mesi');k=['area','scenario','ingresso','rientro']
    assert len(a)==12*(3*len(rules)) and len(f)==len(a)*22 and a.replica11.sum()==72
    assert a.errore.max()<1.e-6 and a.cassa_min.min()>=-1.e-6
    assert (f.groupby(k[:1]+k[2:]+['mese']).durata.nunique()==1).all()
    assert len(join('eta_rosa'))==21*4*4*3*3
    a=a.set_index(k)
    for i,b in f.groupby(k):
        assert len(b)==22 and b.mese.is_unique
        v=a.loc[i]
        np.testing.assert_allclose(v.saldo,b.saldo.iloc[-1])
        np.testing.assert_allclose(np.prod(1+b.r_pct/100),1+v.attivo_pct/100)
        for t,y in [(b.forte==0,'ord_pct'),(b.forte==1,'forti_pct'),(b.oltre5==1,'cinque_forti_pct')]:
            np.testing.assert_allclose(cp(b.loc[t,'r_pct']/100),v[y],atol=1.e-7,equal_nan=True)
        s=b.dropna(subset=['apertura'])
        assert (s.segnale<s.apertura).all() and (s.decisione<s.inizio).all()
        assert abs(b.vsZ_pp-b.r_pct+b.Z_pct).max()<1.e-8
    a.reset_index().groupby(['area','scenario']).agg(conti=('saldo','size'),distinti=('sha','nunique'),repliche_TC11=('replica11','sum'),scarto_max=('errore','max'),cassa_min=('cassa_min','min')).to_csv(R/'controlli.csv',float_format='%.12g')
    print(len(a),'conti',len(f),'mesi',len(got),'richieste',len(out)*4,'confronti',max(t['errore_max'] for t in out))
if __name__=='__main__':verify()
