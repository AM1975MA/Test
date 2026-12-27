import analisi as a
from analisi import np,s,B
raw=s.init('TR');a.setup('TR')
first=s.first.copy();tot=0
for b in range(512):
 keys=[k for i,k in enumerate(a.rev) if b>>i&1]
 s.first=s.ix[~np.isin(s.ix,keys)]
 ids,w,mode,clock=s.trail(raw,True)
 z=a.drop('rev',keys)
 for x,y in zip(z,[ids,w,mode]):
  np.testing.assert_array_equal(x[s.a:s.b],y[s.a:s.b])
 tot+=1
s.first=first
print(tot,'combinazioni TR verificate su identità, pesi e modalità.')
