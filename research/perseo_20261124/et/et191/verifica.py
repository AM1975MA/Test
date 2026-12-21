from indici import *
def check(src,ref,key,columns,how='outer'):
 a=pd.read_csv(O/(src+'.csv'))
 b=pd.read_csv(H/ref).rename(columns={'tasso':'soglia','riferimento':'rif'})
 b.gruppo=b.gruppo.replace({'panieri':'90','40':'40%','60':'60%','80':'80%'})
 if 'freq' in b:b.freq=b.freq.replace({'D':'G'})
 else:
  if src=='indici':a=a.query("freq=='M' and soglia==0 and scenario=='base'")
 cols=dict(zip(columns.split()[::2],columns.split()[1::2]))
 b=b[key+list(cols.values())].rename(columns={v:'rev'+k for k,v in cols.items()})
 u=a.merge(b,on=key,how=how,validate='1:1',indicator=True)
 assert len(a)==len(u) and u._merge.eq('both').all(),u._merge.value_counts()
 peak=0
 for k in cols:
  diff=abs(u[k]-u['rev'+k]); assert diff.notna().all()
  peak=max(peak,diff.max())
 assert peak<1e-8,peak
 print(src,ref,len(a),len(cols),'max',peak)
K='area gruppo mesi freq soglia scenario strategia'.split()
check('indici','revisione/rapporti.csv',K,'Sharpe Sharpe Sortino Sortino sotto sottoMed DD DD osservazioni osservazioni')
check('confronti','revisione/scarti.csv',K+['rif'],'deltaSharpe deltaSh deltaSortino deltaSo appaiatoSharpe appSh appaiatoSortino appSo vinceSharpe vinceSh vinceSortino vinceSo pariSharpe pariSh pariSortino pariSo')
check('bande','revisione/bande.csv','blocco area gruppo indice strategia rif'.split(),'validiFamiglia validiComuni delta differenza sd sd q95 critico inf95 lo sup95 hi p025 p025 p975 p975')
check('indici','filtri190.csv','area gruppo mesi strategia'.split(),'CAGR CAGR DD DD','left')
b=pd.read_csv(O/'bande.csv')
assert (b.inf95.le(0)&b.sup95.ge(0)).all()
