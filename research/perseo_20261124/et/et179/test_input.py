"""Solo controlli tecnici. Le prove sintetiche non producono osservazioni in archivio."""
import tempfile
import acquisizione as f
from acquisizione import *
def verify():
    rows=[]
    def record(label,mode='rifiutato'):
        rows.append(dict(test=label,expected=mode,verified=True,source='sintetico'))
    def reject(label,fn,*args):
        try:fn(*args)
        except (ValueError,AssertionError,FileExistsError):record(label)
        else:raise AssertionError(label)
    now=utc('2040-01-03T08:45:00Z')
    op='2040-01-03T09:00:00Z';end='2040-02-02T09:00:00Z';mature=utc(end)
    u=pd.DataFrame(dict(market='EU',date='2040-01-03',ticker=['TEST_A','TEST_B','TEST_C'],f7=[True,True,False]))
    a=u.assign(p=[.12,.1,.25],down=[.18,.1,.25],sign=[.4,.5,.5],asof_utc='2040-01-02T22:00:00Z',open_utc=op)
    s=pd.DataFrame([dict(market='EU',cut='2040-01-01',last='2039-12-01',weight=.5,n=3,
                           asof_utc='2040-01-02T22:00:00Z',**{'d'+str(j):.01 for j in range(10)})])
    c=pd.DataFrame([dict(market='EU',date='2040-01-03',open_utc=op,end_utc=end,source='solo test')])
    data=dict(zip(INPUT,[a,s,u,c]))
    z=calc(data,now);record('calcolo','accettato')
    for name,file,obj in [('chiave duplicata',0,a.assign(ticker=['TEST_A','TEST_A','TEST_C'])),
            ('titolari diversi',2,u.assign(f7=[False,True,True])),('universo corto',2,u.iloc[:2]),
            ('universo diverso a pari numero',2,u.assign(ticker=['TEST_A','TEST_B','TEST_D'])),
            ('segno errato',0,a.assign(sign=.1)),('probabilità negativa',0,a.assign(p=-.1)),
            ('campo futuro',0,a.assign(ret=0)),('osservazione tardiva',0,a.assign(asof_utc=end)),
            ('calendario difforme',3,c.assign(open_utc='2040-01-03T09:01:00Z')),
            ('trimestre non maturo',1,s.assign(last='2040-01-01')),('peso non ammesso',1,s.assign(weight=.2)),
            ('data senza fuso',1,s.assign(asof_utc='2040-01-02')),('stato tardivo',1,s.assign(asof_utc=end)),
            ('stato mancante',1,s.assign(d1=np.nan))]:
        reject(name,calc,{**data,INPUT[file]:obj},now)
    reject('piano dopo apertura',calc,data,utc(op))
    w={'manifest_sha256':'test','deposited_utc':'2040-01-03T08:50:00Z','witness':'simulazione'}
    reject('deposito alla prima apertura',evidence,z,'test',dict(w,deposited_utc=op),mature)
    reject('ricevuta diversa',evidence,z,'altro',w,mature)
    reject('ricevuta senza riscontro',evidence,z,'test',dict(w,witness=''),mature)
    reject('esito anticipato',evidence,z,'test',w,utc(op))
    y=u.drop(columns='f7').assign(end_utc=end,valid=True,relative=[.05,-.05,.0499])
    reject('esito duplicato',assess,z,pd.concat([y,y.iloc[:1]]))
    reject('esito incompleto',assess,z,y.iloc[:2])
    reject('termine difforme',assess,z,y.assign(end_utc=op))
    reject('rendimento assente',assess,z,y.assign(relative=np.nan))
    v=assess(z,y.assign(valid=[False,False,True]))
    assert v.n.tolist()==[1,0] and np.isnan(v.A2.iloc[-1])
    record('gruppo non misurabile','conservato senza punteggio')
    with tempfile.TemporaryDirectory() as loc:
        p=Path(loc)
        for k,r in data.items():r.to_csv(p/k,index=False)
        f.clock=lambda:now
        f.lock(p)
        reject('sovrascrittura',f.lock,p)
        w['manifest_sha256']=digest(p/'manifesto.sha256')
        pr=p/'ricevuta.json';pr.write_text(json.dumps(w))
        f.clock=lambda:mature
        y.to_csv(p/'esiti.csv',index=False)
        f.score(p,pr)
        val=rd(p/'misura.csv')
        assert val.events.tolist()==[2,2] and np.isclose(val.A0.iloc[0],(.7**2+.8**2+.5**2)/3)
        record('percorso completo e soglia inclusa','accettato')
        (p/'piano.csv').write_text('alterato')
        reject('piano modificato dopo deposito',f.score,p,pr)
    save(rows,'technical.csv')
    print(len(rows),'verifiche su dati sintetici')
if __name__=='__main__':verify()
