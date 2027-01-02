"""Ricalcolo completo dei singoli e verifica indipendente della scorciatoia date.py."""
import casi as c
from casi import *
name=sys.argv[1]
if name=='diretto':
    def ridotto(k):
        p=piano('storico')
        return p[p.date!='2022-12-09'].reset_index(drop=True)
    c.piano=ridotto
    run(name)
    a=np.load(P/'diretto.npz');x=np.load(P/'salta_2022-12-09.npz')
    for f in x.files:np.testing.assert_equal(a[f],x[f])
    print("Omissione ricostruita integralmente e verificata")
else:
    assert name in [t[0] for t in eventi]+['intero']
    k='monte_'+name
    src=inspect.getsource(piano).replace('ridotto.csv','ridotto_'+name+'.csv')
    exec(src,vars(c))
    src=inspect.getsource(run).replace("key.startswith('monte')","False").replace('key==theme','name==theme')
    c.name=name
    exec(src,vars(c));c.run(k)
