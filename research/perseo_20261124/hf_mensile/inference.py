import os,sys,json,time,hashlib
import numpy as np, torch
from pathlib import Path
W=Path(os.environ['PERSEO_WEIGHTS'])
torch.set_num_threads(int(os.environ.get('THREADS','6')))
torch.manual_seed(20261212)
def load(name):
 p=W/name
 if name=='exa':
  from exaone_forecast.finance.forecaster import EXAONEFinanceForecaster
  fc=EXAONEFinanceForecaster(str(p),'cpu')
  ix=[fc.quantiles.index(q) for q in [.1,.5,.9]]
  return lambda x:fc.predict(x,horizon=21)[:,ix,-1]
 if name=='chr':
  from chronos import Chronos2Pipeline
  fc=Chronos2Pipeline.from_pretrained(str(p),device_map='cpu')
  def predict(x):
   v=fc.predict_quantiles(torch.from_numpy(x)[:,None,:],prediction_length=21,quantile_levels=[.1,.5,.9],batch_size=len(x))[0]
   return torch.cat(v,0)[:,-1].float().numpy()
  return predict
 from toto2 import Toto2Model
 from toto2.configuration import Toto2ModelConfig
 from safetensors.torch import load_file
 kw=json.loads((p/'config.json').read_text())
 big=name=='large'
 if big:
  # FP32 weights are memory-mapped. Only the current layer must fit in RAM.
  from unittest.mock import patch
  init=torch.nn.Linear.__init__
  def empty_linear(self,in_features,out_features,bias=True,device=None,dtype=None):
   init(self,in_features,out_features,bias,device='meta',dtype=dtype)
  with patch.object(torch.nn.Linear,'__init__',empty_linear):
   fc=Toto2Model(Toto2ModelConfig(**kw))
  fc.load_state_dict(load_file(str(p/'model.safetensors')),strict=True,assign=True)
  assert all(t.device.type=='cpu' for t in list(fc.parameters())+list(fc.buffers()))
 else:
  fc=Toto2Model(Toto2ModelConfig(**kw))
  fc.load_state_dict(load_file(str(p/'model.safetensors')),strict=True)
 fc.eval()
 def predict(x):
  target=torch.from_numpy(x)[:,None,:]
  mask=target.isfinite()
  with torch.inference_mode():
   y=fc.forecast({'target':target.nan_to_num(),'target_mask':mask,'series_ids':torch.zeros(len(x),1,dtype=torch.long)},horizon=21,decode_block_size=None,has_missing_values=not bool(mask.all()))
  return y[[0,4,8],:,0,-1].T.float().numpy()
 return predict
@torch.inference_mode()
def run(name):
 x=np.load('tmp/x.npy')
 t=time.time(); model=load(name)
 batch={'exa':64,'chr':128,'toto':96,'large':1320}[name]
 print(name,'loaded',time.time()-t,flush=True)
 a=[]
 for i in range(0,len(x),batch):
  y=model(x[i:i+batch]); assert y.shape==(len(x[i:i+batch]),3) and np.isfinite(y).all(),(i,y.shape)
  a.append(y.astype('d')-1)
  if name=='large' or i%(batch*4)==0:print(name,i,round(time.time()-t,1),flush=True)
 pred=np.vstack(a)
 np.save(f'tmp/{name}.npy',pred)
 print(name,pred.shape,hashlib.sha256(pred.tobytes()).hexdigest(),'crossings', (np.diff(pred,axis=1)<0).any(1).sum(),flush=True)
if __name__=='__main__':run(sys.argv[1])
