from model import *
import json,hashlib
a,b=[(PR/(k+'.json')).read_bytes() for k in ['richiesta','risposta']]
req=json.loads(a);tc=json.loads(json.loads(b)['content'][0]['text'])
diff=np.asarray(req['event_returns'])-np.asarray(req['placebo_returns'])
assert len(diff)==tc['n_event']==tc['n_placebo']==878 and abs(diff.mean()-tc['effect'])<1e-14
save([dict(versione=tc['_method']['release'],n=len(diff),python_pb=1e4*diff.mean(),tc_pb=1e4*tc['effect'],
       hash_richiesta=hashlib.sha256(a).hexdigest(),hash_risposta=hashlib.sha256(b).hexdigest())],'tc')
