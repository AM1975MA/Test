from common_j import *
from confirm_j import verified
def ledger(x,signal):
 a=x[x[signal]<=10].sort_values(KEY+['asset','sid']).copy()
 assert a.groupby(I).size().eq(10).all()
 a['mark']=a.open_end/a.open_t1
 assert a.early.sum()==0 or (a.loc[a.early,'exit']<=a.loc[a.early,'maturity']).all()
 assert (a.mark.dropna()>0).all()
 g=a.groupby(KEY+['asset'])
 prev=g.sid.shift(1).eq(a.sid-a.H)
 nxt=g.sid.shift(-1).eq(a.sid+a.H)
 old=g.mark.shift()
 entry=prev&g.exit.shift().eq(a.entry)&~g.early.shift(fill_value=False)&old.notna()&a.open_t1.notna()
 end=nxt&a.exit.eq(g.entry.shift(-1))&~a.early&a.mark.notna()&g.open_t1.shift(-1).notna()
 assert entry.sum()==end.sum()
 np.testing.assert_allclose(a.open_t1[entry],g.open_end.shift()[entry],rtol=1.e-9)
 a['repeat']=prev
 a['retained']=entry
 a['broken']=prev&~entry
 a['new']=~entry
 a['last']=~end
 a['buy']=cross(old.where(entry,0),1.)[1]
 a['sell']=cross(a.mark,end.astype(float))[0]
 a['tickets']=(a.buy>1.e-10).astype(int)+(a.sell>1.e-10).astype(int)
 a['repl_tickets']=a.new.astype(int)+a['last'].astype(int)
 a['volume']=a.buy+a.sell
 a['var']=.5*a.volume*a.flex
 a['full']=20+a.flex
 a['replace']=a.repl_tickets*(10+.5*a.flex)
 a['resize']=a.tickets*10+a['var']
 a['edge']=a.gross_edge
 a['flag']=~a.asof_ok|a.alert|a.holding_alert
 a['method']=signal
 # conserve trade quantities and ticket counts including first and terminal legs
 np.testing.assert_allclose(a.buy.where(entry,1)-g.sell.shift().where(entry,0),1-old.where(entry,0),atol=1.e-10)
 assert not ((a.buy>1.e-10)&(g.sell.shift()>1.e-10)&entry).any()
 return a
def aggregate(a):
 g=a.groupby(I)
 q=g[['gross','edge','replace','full','resize','volume','var','tickets','repl_tickets','flex','repeat','retained','broken','floor']].mean()
 q['date']=g.date.first();q['used']=g.used.all();q['obs']=g.gross.count()
 q['old']=g.spread_bps.count();q['flag']=g.flag.sum();q['missing']=10-q.obs
 q['ok']=q.used&q.obs.eq(10)&g.resize.count().eq(10)&g.flex.count().eq(10)
 for col in ['edge','gross','replace','full','resize','volume','var','tickets','repl_tickets','flex']:
  q.loc[~q.ok,col]=np.nan
 return q.reset_index()
def run():
 verified()
 allrows=[];summary=[];grid=[];recovery=[];breakdown=[]
 for m in MARKETS:
  x=pd.read_parquet(P/(m+'.parquet'))
  a=ledger(x,'original');b=ledger(x,'momentum')
  z=aggregate(a).merge(aggregate(b),on=I+['date'],suffixes=('','_m'),validate='1:1')
  pd.concat([a,b],ignore_index=True).to_parquet(P/(m+'_ledger.parquet'),index=False,compression='zstd')
  allrows.append(z)
  for key,q in z.groupby(KEY):
   f=dict(zip(KEY,key));q=q.sort_values('sid')
   assert q.sid.diff().dropna().eq(key[2]).all()
   for period,w in [('all',q),('before2026',q[q.date.dt.year<2026]),('2026',q[q.date.dt.year==2026])]:
    u=w[w.ok];v=w[w.ok&w.ok_m];f1=dict(**f,period=period)
    ok=v.old.ge(8)&v.old_m.ge(8)
    for name,p in [('strict8',v[ok]),('recovered',v[~ok]),('both10',v[(v.old==10)&(v.old_m==10)]),('any',v)]:
     dg=p.edge-p.edge_m
     recovery.append(dict(**f1,group=name,n=len(p),gross=dg.mean(),delta_full=(dg-p.full+p.full_m).mean(),delta_resize=(dg-p['resize']+p.resize_m).mean()))
    for col in ['full','replace','resize']:
     for fee in (0,5,10):
      for mult in [1,2,3]:
       def expense(w,s):
        ticket=2 if col=='full' else w[('repl_tickets' if col=='replace' else 'tickets')+s]
        return mult*(w[col+s]+(fee-10)*ticket)
       net=u.edge-expense(u,'')
       delta=v.edge-v.edge_m-expense(v,'')+expense(v,'_m')
       grid.append(dict(**f1,scenario=col,fee=fee,multiple=mult,net_edge=net.mean(),**stats(delta)))
    stat=stats(v.edge-v.edge_m-v['resize']+v.resize_m)
    adj=w[w.sid!=q.sid.min()]
    clean=v[(v.flag==0)&(v.flag_m==0)]
    summary.append(dict(**f1,scheduled=len(w),used=w.used.sum(),complete=len(u),missing=w.missing.sum(),common=len(v),excluded=len(w)-len(v),
     replacement=1-adj['repeat'].mean(),replacement_m=1-adj.repeat_m.mean(),broken=round(w.broken.sum()*10),
     gross=u.gross.mean(),edge=u.edge.mean(),cost_full=u.full.mean(),cost_replace=u['replace'].mean(),cost_resize=u['resize'].mean(),
     traded=u.volume.mean(),trades=u.tickets.mean()*10,spread_resize=u['var'].mean(),fee_resize=10*u.tickets.mean(),
     net_full=(u.edge-u.full).mean(),net_replace=(u.edge-u['replace']).mean(),net_resize=(u.edge-u['resize']).mean(),
     gross_delta=(v.edge-v.edge_m).mean(),full_delta=(v.edge-v.edge_m-v.full+v.full_m).mean(),replace_delta=(v.edge-v.edge_m-v['replace']+v.replace_m).mean(),
     paired_cost=v['resize'].mean(),paired_cost_m=v.resize_m.mean(),paired_var=v['var'].mean(),paired_var_m=v.var_m.mean(),
     delta=stat['mean'],t=stat['t'],p=stat['p'],lo=stat['lo'],hi=stat['hi'],hit=stat['hit'],clean_n=len(clean),clean_delta=(clean.edge-clean.edge_m-clean.resize+clean.resize_m).mean()))
    if m=='USA' and key[-1]==5:
     for label,sign,j in [('Alfy',1,a),('Momentum',-1,b)]:
      r=j[(j['view']==key[1])&(j.H==5)&j.sid.isin(v.sid)]
      for theme,h in r.groupby('theme'):
       breakdown.append(dict(**f1,model=label,theme=theme,n=len(h),weight=len(h)/(10*len(v)),gross_part=sign*h.edge.sum()/(10*len(v)),cost_part=sign*h['resize'].sum()/(10*len(v)),net_part=sign*(h.edge-h['resize']).sum()/(10*len(v))))
 pd.concat(allrows,ignore_index=True).to_parquet(P/'paired.parquet',index=False)
 s=pd.DataFrame(summary)
 w=s.period=='all';s.loc[w,'holm']=holm(s.loc[w,'p'])
 s.to_csv(R/'rotation.csv',index=False)
 pd.DataFrame(grid).to_csv(R/'sensitivity.csv',index=False)
 pd.DataFrame(recovery).to_csv(R/'recovery.csv',index=False)
 pd.DataFrame(breakdown).to_csv(R/'themes.csv',index=False)
 print(s[w].round(4).to_string(index=False))
if __name__=='__main__':run()
