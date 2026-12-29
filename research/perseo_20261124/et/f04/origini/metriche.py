"""Verifiche indipendenti su tabelle archiviate. Eseguire indicando la cartella degli originali."""
from riesegui import *
import json,openpyxl
files=ingressi(sys.argv[1])
def z(n):return zipfile.ZipFile(files[n])
def trova(a,k):
    ll=[v for v in a.namelist() if v.endswith('/'+k) or v==k];assert len(ll)==1,k
    return a.read(ll[0])
def df(a,k):return pd.read_csv(io.BytesIO(trova(a,k)),compression='gzip' if k.endswith('.gz') else None)
test=[]
def check(n,componente,nbase,originale,calcolo,atol=1e-8):
    a,b=np.array(originale,float),np.array(calcolo,float)
    assert a.shape==b.shape and a.size and np.isfinite(a).all() and np.isfinite(b).all(),(n,componente)
    d=np.abs(a-b)
    tab=['OLC'+str(n),componente,nbase,len(a),a.size,atol,int((d>atol).sum()),float(d.max())]
    print(*tab,flush=True);test.append(tab)
def rendimento(v):
    nav=np.exp(np.r_[0,np.cumsum(v)])
    ann=np.mean(v)*252
    return np.expm1(ann),np.min(nav/np.maximum.accumulate(nav))-1,np.expm1(np.sum(v)),ann
def periodi(y):
    return {'MAIN':(y>=2021)&(y<=2024),'FULL':(y>=2019)&(y<=2026),'RECENT':y>=2024,'2024':y==2024,'2025':y==2025,'2026_PART':y==2026}
def indici(d,s):
    keys=[c for c in ('market','arm','variant','allocation','policy','fee','friction') if c in s]
    g={k:sub.sort_values('date') for k,sub in d.groupby(keys,dropna=False)}
    for _,r in s.iterrows():
        a=g[tuple(r[k] for k in keys)]
        assert not a.date.duplicated().any()
        yield a,r,pd.to_datetime(a.date).dt.year.to_numpy()
def logret(n,sigla):
    a=z(n);s=df(a,sigla+'_NATIVE_SCORECARD.csv')
    d=df(a,sigla+('_DAILY_LOGRET.csv.gz' if sigla in ('OLC97C_INTERACTION','OLC97D') else '_NATIVE_DAILY_LOGRET.csv.gz'))
    orig=[];calc=[]
    for g,r,y in indici(d,s):
        v=g.log_return.to_numpy()[periodi(y)[r.period]]
        if 'sessions' in r or 'n_sessions' in r:assert len(v)==r.get('sessions',r.get('n_sessions'))
        nc=4 if 'log_ann' in r else 3
        orig.append([r[q] for q in ['cagr','maxdd','total_return','log_ann'][:nc]])
        calc.append(rendimento(v)[:nc])
    check(n,sigla+' diario e scorecard',len(d),orig,calc)
for n in [80,93,97]:logret(n,'OLC'+str(n))
for k in ['OLC97B','OLC97C_INTERACTION','OLC97D']:logret(97,k)
def nav(n,prefix,diario):
    a=z(n);s=df(a,prefix+'_SCORECARD.csv').rename(columns={'stop_friction':'friction','native_CAGR_FULL':'CAGR_FULL','native_MaxDD_FULL':'MaxDD_FULL'})
    d=df(a,diario).rename(columns={'stop_friction':'friction'})
    orig=[];calc=[]
    for g,r,y in indici(d,s):
        v=np.diff(np.log(np.r_[1.,g.nav]))
        if n==101:v,y=v[:-1],y[1:]
        else:assert np.allclose(v,g['lr' if n==102 else 'day_logr'],atol=1e-10,rtol=0)
        orig.append([r.CAGR_FULL,r.MaxDD_FULL,r.CAGR_MAIN,r.MaxDD_MAIN])
        calc.append([*rendimento(v)[:2],*rendimento(v[periodi(y)['MAIN']])[:2]])
    check(n,prefix+' NAV e scorecard',len(d),orig,calc)
nav(101,'OLC101_NATIVE','OLC101_NATIVE_DAILY.csv')
nav(101,'OLC101_CONSERVATIVE','OLC101_CONSERVATIVE_NAV.csv')
nav(102,'OLC102','OLC102_DAILY.csv.gz')
nav(103,'OLC103_NATIVE','OLC103_NATIVE_DAILY.csv.gz')
a=z(100);s=df(a,'OLC100_NATIVE_FORWARD_SCORECARD.csv');d=df(a,'OLC100_FORWARD_MONTHLY_NATIVE.csv')
g=d.groupby(['market','arm']).return_pct.apply(lambda x:np.prod(1+x/100)-1)
h=s.loc[(s.fee==.001)&(s.stop_friction==.001)&(s.period=='AUG3_NOV2')].set_index(['market','arm']).gross_return
h=h.reindex(g.index)
assert len(g)==len(h) and len(d)==3*len(h)
check(100,'Tre mesi e cumulato agosto–ottobre',len(d),h,g.reindex(h.index))
a=z(59);g=df(a,'OLC59_COVERAGE_ALL_183.csv');s=json.loads(trova(a,'OLC59_SUMMARY.json'))
yes=g.dukascopy_id.notna()
assert (yes==(g.free_bidask_candidate=='YES_BROKER_CFD_PROXY')).all()
assert sorted(g[yes].ticker.unique())==sorted(s['candidate_symbols'])
assert (g.venue_quote_verified=='NO').all() and (g.venue_auction_verified=='NO').all()
check(59,'Copertura e corrispondenze con proxy',len(g),[s[k] for k in ('manifest_rows','usa_rows','eu_rows','dukascopy_proxy_candidates','candidate_share_all','candidate_share_USA')],[len(g),sum(g.market=='USA'),sum(g.market=='EU'),yes.sum(),yes.mean(),yes[g.market=='USA'].mean()])
a=zipfile.ZipFile(files['ETF_Research_OLC47_OLC52_ARCHIVIO_20261105.zip'])
def nested(k):return zipfile.ZipFile(io.BytesIO(trova(a,k)))
b=nested('ETF_TEST_SEQUENCE_20261104_RISULTATI_VERIFICATI.zip')
s=df(b,'stage1/native_olc19_scorecard.csv');d=df(b,'stage1/monthly_nav_returns.csv')
o=[];c=[]
for r in s.itertuples():
    if r.period=='FULL':continue
    mask=d.year.between(2021,2024) if r.period=='ACTIVE2021_2024' else d.year==int(r.period)
    g=d[mask&(d.market==r.market)&(d.model==r.model)]
    if not len(g):continue
    assert g.n_days.sum()==r.n
    x=np.log1p(g.net_return).sum()
    o.append((r.period_return,r.annual_log,r.cagr));c.append((np.expm1(x),252*x/r.n,np.expm1(252*x/r.n)))
check(47,'Stage1 composizione mesi e annualizzazione',len(d),o,c)
b=nested('ETF_EU_AUDIT_RESEARCH_20261105_VERIFICATO.zip')
for part in ['FACTOR','OPPORTUNITY']:
    s=df(b,'OLC48_'+part+'_SCORECARD.csv');d=df(b,'OLC48_'+part+('_MONTHLY_PROXY' if part=='FACTOR' else '_OOF')+'.csv')
    o=[];c=[]
    for r in s.itertuples():
        g=d[d.year.between(*map(int,r.period.split('_')))&(d.model==r.model)].sort_values('signal_date')
        if part=='FACTOR':
            v=np.log1p(g.gross_return.to_numpy())
            o.append((r.gross_cagr_12m,r.period_return_pct,r.mean_bp_month,r.max_dd_month))
            c.append((100*np.expm1(np.mean(v)*12),100*np.expm1(np.sum(v)),np.mean(v)*10000,100*rendimento(v)[1]))
        else:
            g=g[(g.market==r.market)&(g.target==r.target)]
            v=g.pred-g.actual
            o.append((r.RMSE_bp,r.MAE_bp,r.bias_bp));c.append((np.sqrt(np.mean(v**2)),np.abs(v).mean(),np.mean(v)))
        assert len(g)==r.months
    check(48,part,len(d),o,c)
s=df(b,'PIT_MATURITY_DECISIONS.csv')
v=s.base_1.ne(s.chosen_1)|s.base_2.ne(s.chosen_2)
check(48,'Cambi coppia alla scadenza del requisito',len(s),s.changed,v)
assert trova(a,files[50].name)==files[50].read_bytes()
x=openpyxl.load_workbook(files[50],read_only=True,data_only=True)
assert 'ETF_OLC49_EU_RISK_20261105' in x['NOTE']['B2'].value
for days in ('63','126'):
    def righe(nome):return np.array([r[1:12] for r in list(x[nome].values)[4:] if len(r)>=12 and all(isinstance(t,(int,float)) for t in r[1:12])])
    r=righe('EU_'+days)
    check(50,'Delta dal 50/50 EU '+days,len(r),righe('EU_delta_'+days),r-r[0])
x=openpyxl.load_workbook(io.BytesIO(trova(a,'OLC51_confronto_pesi_EU_USA_20261105.xlsx')),read_only=True,data_only=True)
for nm in ['Costi','Tutte 54']:
    r=np.array([v[1:] for v in list(x[nm].values)[3:] if len(v)>5 and all(isinstance(t,(int,float)) for t in v[1:])])
    if nm=='Costi':check(51,'Differenza costi EU e USA',len(r),r[:,[2,5]],100*(r[:,[1,4]]-r[:,[0,3]]))
    else:check(51,'Delta dal 50/50, tutte le varianti',len(r),r[:,-2:],100*(r[:,[0,5]]-r[0,[0,5]]))
# Annualizzazione a 252 sedute e denominatori dei pannelli nativi.
cnt=df(z(80),'OLC80_NATIVE_SCORECARD.csv').query("variant=='ORIGINAL' and fee==0.001").set_index(['market','period']).sessions
def ann(m,v,p='MAIN'):return np.expm1(np.log1p(v).sum()*252/cnt[m,p])
o=[];c=[]
for m,nm in [('EU','Europa annui'),('USA','USA annui')]:
    for row in list(x[nm].values)[3:14]:
        if len(row)==10 and all(isinstance(t,(int,float)) for t in row[1:]):
            o.append(row[9]);c.append(ann(m,row[3:7]))
check(51,'CAGR 2021–24 EU e USA',len(o),o,c)
x=openpyxl.load_workbook(files[50],read_only=True,data_only=True)
o=[];c=[]
for m in ['EU','USA']:
    for d in ['63','126']:
        for row in x[m+'_'+d].values:
            if len(row)>=11 and all(isinstance(t,(int,float)) for t in row[1:11]):
                o.append([row[9],row[10]]);c.append([ann(m,row[3:7]),ann(m,row[1:9],'FULL')])
check(50,'CAGR 2021–24 e intero periodo EU e USA',len(o),o,c)
x=openpyxl.load_workbook(files[52],read_only=True,data_only=True)
s={r[0]:r[1] for r in x['Sintesi EU'].values if len(r)>6 and isinstance(r[1],(int,float))}
g={r[0]:ann('EU',r[1:5]) for r in x['Rendimenti annui EU'].values if len(r)>5 and isinstance(r[1],(int,float))}
assert s.keys()==g.keys()
check(52,'CAGR 2021–24 EU',len(g),list(s.values()),[g[k] for k in s])
x=openpyxl.load_workbook(files[54],read_only=True,data_only=True)
s={r[0]:(r[1],r[3]) for r in x['Sintesi'].values if len(r)==5 and type(r[1])==float}
link={'OLC52 rischio':'OLC52 — 3 fattori rischio','OLC54 curva 3f':'OLC54 — 3 fattori BCE','OLC54 sola pendenza':'OLC54 — sola pendenza BCE'}
g={}
for m,y,k,v,_ in x['Rendimenti_annui'].values:
    if m in ('EU','USA') and 2021<=y<=2024:g.setdefault((m,link.get(k,k)),[]).append(v)
assert len(g)==10 and all(len(v)==4 for v in g.values())
check(54,'CAGR 2021–24 EU e USA',sum(map(len,g.values())),[s[k][int(m=='USA')] for m,k in g],[ann(m,v) for (m,k),v in g.items()])
with open('ricalcoli.csv','w') as f:
    w=csv.writer(f);w.writerow(['sigla','componente','righe_fonte','righe_verificate','numeri','tolleranza_assoluta','fuori_tolleranza','errore_max']);w.writerows(test)
