import fit147 as f
f.F=f.data()
p=f.pd.read_csv('et147s/lock.csv')
for m,g in p.groupby('m'):
    u=g.sort_values('date').iloc[0]
    _,r=f.fit((m,u.date))
    assert r[-1]==u.sha256
    print(m,u.date,'OK')
