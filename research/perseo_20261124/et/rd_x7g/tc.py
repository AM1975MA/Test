from prova import *
import json,hashlib
a,b=[(Q/(k+'.json')).read_bytes() for k in ('tc_in','tc_out')]
req=json.loads(a);tc=json.loads(json.loads(b)['content'][0]['text'])
x=pd.read_parquet(Q/'USA_5.parquet')
u=x.loc[x.icL.notna()&(x.fase==0)]
np.testing.assert_allclose(req['event_returns'],u.topL)
np.testing.assert_allclose(np.sort(req['placebo_returns']),np.sort(u.topF))
assert len(u)==tc['n_event']==tc['n_placebo'] and abs((u.topL-u.topF).mean()-tc['effect'])<1e-14
save([dict(versione=tc['_method']['release'],n=len(u),python_pb=1e4*(u.topL-u.topF).mean(),tc_pb=1e4*tc['effect'],
       hash_richiesta=hashlib.sha256(a).hexdigest(),hash_risposta=hashlib.sha256(b).hexdigest(),permutazione=tc['permutation']['p'])],'tc')
