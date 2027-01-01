"""Financial checkpoints. Close-to-close total return path as proxy for open-to-open.
Output steps 2..H+1 are aligned to the requested holding period."""
import torch,numpy as np,time,json
from safetensors.torch import load_file
from tdecoder import PatchedTimeSeriesDecoder,TimesFMConfig
@torch.inference_mode()
def times(R):
    dr='TimesFM_8M_2023_Global/'
    c=json.load(open(dr+'config.json'))
    cfg=TimesFMConfig(**{k:v for k,v in c.items() if k in TimesFMConfig.__dataclass_fields__})
    model=PatchedTimeSeriesDecoder(cfg)
    d=load_file(dr+'model.safetensors')
    model.load_state_dict({k.removeprefix('model.'):v for k,v in d.items()},strict=True)
    model.eval()
    def f(x):return model(x,torch.zeros_like(x),torch.zeros((len(x),1),dtype=torch.long))[:,-1,:22].numpy()
    pred=np.concatenate([f(x) for x in R.split(256)])
    assert np.isfinite(pred).all()
    np.testing.assert_allclose(f(R[:2]),pred[:2],atol=2.e-6,rtol=1.e-4)
    np.save('private/times.npy',pred)
    print('TimesFM',pred.shape,'q10>q90',np.mean(pred[:,:,1]>pred[:,:,9]),flush=True)
@torch.inference_mode()
def chron(R):
    from chronos import ChronosPipeline
    model=ChronosPipeline.from_pretrained('Chronos_Tiny_2023_Global',local_files_only=True)
    results=[];start=time.time()
    for i,x in enumerate(R.split(48)):
        torch.manual_seed(197503+i)
        pred=model.predict(x,prediction_length=22,num_samples=8).numpy()
        results.append(pred)
        if i%10==0:print(i*48,len(R),round(time.time()-start,1),flush=True)
    pred=np.concatenate(results)
    assert np.isfinite(pred).all()
    np.save('private/chronos.npy',pred)
if __name__=='__main__':
    R=torch.tensor(np.load('private/features.npz')['r'])
    times(R);chron(R)
