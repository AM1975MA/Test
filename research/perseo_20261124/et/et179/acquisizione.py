"""Controlli L03 per singoli piani P01. Nessuna raccolta, trasmissione o ordine.
Usare solo con dati autentici, calendario e deposito verificati esternamente. Vedere AVANTI.md."""
from shared import *
import sys,json,datetime as dt
SCHEMA={
 'piano.csv':'market date ticker f7 p down sign asof_utc open_utc',
 'stato.csv':'market cut last weight n asof_utc '+' '.join('d'+str(i) for i in range(10)),
 'universo.csv':'market date ticker f7',
 'calendario.csv':'market date open_utc end_utc source',
 'esiti.csv':'market date ticker end_utc valid relative'}
INPUT=list(SCHEMA)[:4]
def need(test,why):
    if not test:raise ValueError(why)
def utc(t):
    x=pd.Timestamp(t)
    need(pd.notna(x) and x.tzinfo is not None and x.utcoffset()==dt.timedelta(0),'orario UTC esplicito richiesto')
    return x.tz_convert('UTC')
def day(t):
    need(isinstance(t,str) and dt.date.fromisoformat(t).isoformat()==t,'data ISO')
    return t
def one(t,k):
    need(t[k].nunique(dropna=False)==1,'valori diversi per '+k)
    return t[k].iloc[0]
def columns(a,k):
    need(set(a.columns)==set(SCHEMA[k].split()) and len(a)>0,k+' schema')
    if 'ticker' in a:
        need(a.ticker.notna().all() and a.ticker.map(lambda s:isinstance(s,str) and bool(s) and s.strip()==s).all() and
             a.ticker.is_unique,'ticker mancante, duplicato o malformato')
    if 'f7' in a:need(a.f7.isin([True,False]).all() and a.f7.sum()==2,'servono due titolari')
def inp(folder,names):
    return {f:rd(folder/f,dtype={'ticker':str}) for f in names}
def calc(data,now):
    for f in INPUT:
        columns(data[f],f);need(not data[f].isna().any().any(),'dati mancanti')
    a,s,u,c=[data[f] for f in INPUT]
    need(len(c)==len(s)==1,'stato o calendario multipli')
    m=one(a,'market');d=day(one(a,'date'))
    need(m in M and m==one(c,'market')==one(s,'market') and d==day(one(c,'date')),'area o data incompatibile')
    need(len(a)==one(s,'n')==len(u) and sorted(map(tuple,a[KEY+['f7']].values))==sorted(map(tuple,u[KEY+['f7']].values)),'universo diverso')
    need(isinstance(one(c,'source'),str) and one(c,'source').strip(),'fonte assente')
    op=utc(one(a,'open_utc'));end=utc(one(c,'end_utc'))
    need(op==utc(one(c,'open_utc')) and op.date().isoformat()==d and now<op<end,'calendario o termine non valido')
    q=pd.Period(d,freq='Q').start_time.date().isoformat()
    need(day(one(s,'cut'))==q and day(one(s,'last'))<q,'esito di training troppo recente')
    at=utc(one(s,'asof_utc'))
    need(pd.Timestamp(one(s,'last'),tz='UTC')<=at<=now,'stato tardivo o impossibile')
    need(a.asof_utc.map(utc).max()<=now,'informazione successiva')
    z=a.p+a.down
    need(a.p.between(0,1).all() and a.down.between(0,1).all() and a.sign.between(0,1).all()
       and z.between(0,1).all() and np.allclose(z*a.sign,a.p,rtol=0.,atol=1.e-12),'segno incoerente')
    result=a[KEY+['f7','sign']].copy()
    result['A0']=z
    result['A1'],result['A2']=calibrated(z,one(s,'weight'),s[['d'+str(i) for i in range(10)]].values[0])
    result['open_utc']=op.isoformat();result['end_utc']=end.isoformat();result['registered_utc']=now.isoformat()
    return result
def clock():return pd.Timestamp.now(tz='UTC')
def lock(folder):
    start=clock();src=inp(folder,INPUT)
    z=calc(src,start);need(day(one(z,'date'))>'2026-12-20','data già storica')
    raw=z.to_csv(index=False).encode()
    need(clock()<utc(one(z,'open_utc')),'apertura raggiunta')
    with (folder/'previsione.csv').open('xb') as f:f.write(raw)
    buf=''.join(digest(folder/name)+'  '+name+chr(10) for name in INPUT+['previsione.csv'])
    with (folder/'manifesto.sha256').open('x') as f:f.write(buf)
    print('Richiesto deposito esterno prima dell’apertura. Impronta del manifesto',digest(folder/'manifesto.sha256'))
def evidence(z,sha,w,now):
    need(set(w)=={'manifest_sha256','deposited_utc','witness'} and w['manifest_sha256']==sha and
      isinstance(w['witness'],str) and w['witness'].strip(),'ricevuta incompleta o differente')
    need(utc(one(z,'registered_utc'))<=utc(w['deposited_utc'])<utc(one(z,'open_utc'))<utc(one(z,'end_utc'))<=now,'deposito tardivo o esito immaturo')
def assess(z,v):
    columns(v,'esiti.csv')
    need(utc(one(v,'end_utc'))==utc(one(z,'end_utc')),'termine difforme')
    g=z.merge(v.drop(columns='end_utc'),on=KEY,how='outer',indicator=True,validate='1:1')
    need(g._merge.eq('both').all() and g.valid.isin([True,False]).all(),'chiavi o validità difformi')
    ok=g.valid.eq(True)
    need(np.isfinite(g.loc[ok,'relative']).all(),'rendimento mancante')
    rows=[]
    for group,mask,tot in [('all',ok,len(g)),('F7',ok & g.f7.eq(True),2)]:
        t=g[mask];event=t.relative.abs().ge(.05).astype(float)
        rows.append(dict(m=one(z,'market'),date=one(z,'date'),month=one(z,'date')[:7],group=group,n=len(t),total=tot,
            events=int(event.sum()),**{k:((t[k]-event)**2).mean() for k in ('A0','A1','A2')}))
    return pd.DataFrame(rows)
def score(folder,proof):
    receipt=json.loads(proof.read_text())
    path=folder/'manifesto.sha256'
    expected=''.join(digest(folder/name)+'  '+name+chr(10) for name in INPUT+['previsione.csv'])
    need(path.read_bytes()==expected.encode(),'file modificato')
    z=rd(folder/'previsione.csv',dtype={'ticker':str})
    evidence(z,digest(path),receipt,clock())
    need(day(one(z,'date'))>'2026-12-20','dato storico')
    recalc=calc(inp(folder,INPUT),utc(one(z,'registered_utc')))
    pd.testing.assert_frame_equal(recalc,z,check_dtype=False,rtol=0,atol=1.e-13)
    out=assess(z,inp(folder,['esiti.csv'])['esiti.csv'])
    out['manifest_sha256']=digest(path);out['receipt_sha256']=digest(proof);out['outcome_sha256']=digest(folder/'esiti.csv')
    out.to_csv(folder/'misura.csv',index=False,mode='x')
    print('Verifica formale conclusa. Autenticità e orario della ricevuta richiedono riscontro esterno.')
if __name__=='__main__':
    if len(sys.argv)==3 and sys.argv[1]=='registra':lock(Path(sys.argv[2]))
    elif len(sys.argv)==4 and sys.argv[1]=='misura':score(Path(sys.argv[2]),Path(sys.argv[3]))
    else:raise SystemExit('Consultare AVANTI.md')
