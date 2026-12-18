from tag import *
def read(k):return pd.read_csv(O/(k+'.csv'))
t=pd.concat([read('monthly_'+m) for m in markets])
a=read('frozen').merge(t,on=['m','h','month','tag'],validate='1:1')
a['year']=a.month.str[:4]
save(a.groupby(['m','h','year','tag'])[['base','trend','frozen','model']].mean().reset_index(),'memory')
b=read('bands')
q=b.groupby(['m','control','tag']).agg(low=('low','min'),high=('high','max')).reset_index()
q['positive']=q.low>0
q['negative']=q.high<0
save(q,'evidence')
p=read('pending').merge(read('results'),on=['m','h','tag'],validate='1:1')
assert (p.total==p.issued).all()
p['missing']=p.total-p.n-p.pending
assert p.missing.min()>=0 and (p.tp<=p.pos).all() and (p.tp<=p.alert).all()
save(p[['m','h','tag','issued','n','missing','pending']],'availability')
u=read('results')
for c in ['base','trend','previous','impulse','efficiency','range','volatility','model']:
    assert u[c].between(0,1).all()
u['skill']=1-u.model/u.base;u['lift']=u.precision/u.rate
u=u.merge(read('distinct').rename(columns={'recall':'event_recall'}),on=['m','tag','h'])
save(u[['m','h','tag','n','rate','precision','lift','tp','fp','recall','event_recall','median_lead','verified','available','warned','skill']],'focus')
