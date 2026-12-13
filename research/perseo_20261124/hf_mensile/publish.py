"""Export research tables. No weights, prices, ticker lists, broker data or raw matrices."""
from evaluate import *
import lzma,io
def compact(frame,file):
 # Rounded cash fields are for display. Tests always run on the original precision.
 with lzma.open('results/'+file+'.csv.xz','wt',preset=3) as out:
  frame.to_csv(out,index=False)
def ledger(arms):
 ids=ks=['market','arm','scenario']
 decisions=get('decisioni',arms)
 common=pd.read_csv('results/scelte_comuni.csv.gz',parse_dates=['date'])
 comp=decisions.merge(common,how='left',on=K+['arm'],validate='m:1',suffixes=('','_ref'))
 assert len(decisions)==3*len(arms)*4*58
 assert comp.common_action.eq(comp.action_ref).all() and comp.common_proposal.eq(comp.proposal_ref).all()
 trades=c.check_sessions(get('eseguiti',arms))
 trades['invalid_session']=trades.date_unknown|trades.off_session
 volume=trades.groupby(ids).agg(fills=('date','size'),unknown=('date_unknown','sum'),off_session=('off_session','sum'),
   volume_flags=('volume_flag','sum'),missing_low=('low_absent','sum'),low_above_open=('low_above_open','sum')).reset_index()
 save(volume,'sedute',False)
 print('sessions',volume.iloc[:,3:].sum().to_dict(),flush=True)
 pos=get('posizioni',arms)
 nav=get('nav',arms)
 codes={k:'i'+str(i+1) for i,k in enumerate(sorted(set(pos.ticker)|set(trades.ticker)|set(nav.a)|set(nav.b)|set(decisions.challenger)|set(decisions.proposed)|set(decisions.a)|set(decisions.b)))}
 codes['']=''
 for df,cols in [(pos,['ticker']),(trades,['ticker']),(decisions,['challenger','proposed','a','b']),(nav,['a','b'])]:
  for col in cols:
   df[col]=df[col].map(codes)
   assert not df[col].isna().any()
 decisions['locked_count']=decisions.locked.str.split().str.len()
 compact(decisions.drop(columns=['locked','family']),'decisioni')
 quotes=get('preventivi',arms)
 compact(quotes.drop(columns=['challenger']),'preventivi')
 pos=pos[ids+['date','ticker','observed']]
 trades=trades[ids+['date','ticker','kind','action','notional','fee','volume_flag','date_unknown','off_session','low_absent','low_above_open']].copy()
 trades[['notional','fee']]=trades[['notional','fee']].round(6)
 nav=nav[ids+['date','nav','cash_after','action','a','b','A','B','rebalance','stops','blocked','reentries','n_held','stale_open','exposure_after']].copy()
 nav[['nav','cash_after','exposure_after']]=nav[['nav','cash_after','exposure_after']].round(6)
 for m in M:
  for name,df in [('eseguiti',trades),('nav',nav),('posizioni',pos)]:
   compact(df[df.market.eq(m)].sort_values(['date','scenario','arm'],kind='stable'),name+'_'+m)
def forecasts(arms):
 z=select_panel()
 data=z.drop(columns=['ticker']).copy()
 fields=[]
 for model in ['chr','toto','exa','large']:
  f=np.load('tmp/'+model+'.npy')
  assert np.isfinite(f).all() and np.all(np.diff(f,axis=1)>=0)
  for j,q in enumerate([10,50,90]):data[model+'_q'+str(q)]=f[:,j]
  fields.append(dict(model=model,n=len(f),crossings=int((np.diff(f,axis=1)<0).any(1).sum()),sha256=hashlib.sha256(f.tobytes()).hexdigest()))
 data['row']=np.arange(len(data));audit=pd.read_csv('tmp/universe.csv')
 assert audit.ticker.equals(z.ticker)
 d=audit.drop(columns=['ticker']);d.insert(0,'row',np.arange(len(audit)))
 save(d,'origini')
 data[['last','n']]=audit[['last','n']]
 save(data,'previsioni');save(pd.DataFrame(fields),'inferenza',False)
 stock=pd.read_pickle('tmp/stock.pkl').sort_values(H).reset_index(drop=True)
 assert stock[H].reset_index(drop=True).equals(z.loc[z.date>=B,H].reset_index(drop=True))
 est=stock[K+['position','in10','incumbent','local','level','orig_score','dispersion']+arms].copy()
 est['row']=data.loc[data.date>=B,'row'].to_numpy()
 compact(est,'punteggi')
 flags=stock[K+['end','month_end','prices','valid','monthly_valid']].drop_duplicates()
 assert len(flags)==3*58
 save(flags.assign(early=flags.end.lt(flags.month_end)),'copertura',False)
 scores=pd.read_pickle('tmp/scores.pkl')
 compact(scores.drop(columns=['challenger','old','keep']),'azioni')
def manifest():
 folder=Path('results')
 with open(folder/'SHA256SUMS','w') as f:
  for p in sorted(folder.glob('*.csv*')):
   h=hashlib.sha256(p.read_bytes()).hexdigest()
   print(h,'',p.name,file=f)
if __name__=='__main__':
 arms=json.loads(Path('tmp/arms.json').read_text())
 assert len(arms)==17
 forecasts(arms);ledger(arms);manifest()
