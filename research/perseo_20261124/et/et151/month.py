import sys
sys.path[:0]=['et143','et137/c']
from panel import panel,pd,np
from draw import draw
f=panel().query("'2024'<=date<'2026-10'").copy()
print(f.groupby('market').valid.agg(['size','sum']),f[~f.valid].groupby(['market','date']).size())
f[['market','date','ticker','end','gain','R','family_id']].to_csv('et151/base.csv',index_label='row')
data,log,_=draw()
lock=pd.read_csv('et137/c/lock.csv')
assert log[['U','H','P']].equals(lock[['U','H','P']])
for m,g in f.groupby('market'):
 dates=sorted(g.date.unique())
 np.savez_compressed('et151/'+m+'_random.npz',**{k:np.stack([data[m,d][j] for d in dates]) for k,j in zip(['U','H','P'],[3,4,5])})
