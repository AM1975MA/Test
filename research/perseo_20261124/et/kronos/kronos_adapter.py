"""Perseo KR. Incremental CPU decoding for the official Kronos miniature model.
Reference implementation from shiyu-coder/Kronos, MIT. No model retraining.
"""
import numpy as np, torch, time, sys
from model.kronos import Kronos,KronosTokenizer,sample_from_logits,auto_regressive_inference
from torch.nn.functional import scaled_dot_product_attention as sdpa
def load():
    return (Kronos.from_pretrained('Kronos-mini').eval(),KronosTokenizer.from_pretrained('Kronos-Tokenizer-2k').eval())
def heads(a,x):
    return x.view(len(x),-1,a.n_heads,a.head_dim).transpose(1,2)
def inc(blocks,x,cache):
    for i,b in enumerate(blocks):
        v=b.norm1(x);a=b.self_attn
        q,k,u=[heads(a,w(v)) for w in [a.q_proj,a.k_proj,a.v_proj]]
        n=0 if i not in cache else cache[i][0].shape[2]
        co,si=a.rotary._update_cos_sin_cache(q,n+q.shape[2]); co=co[:,:,n:];si=si[:,:,n:]
        q,k=[z*co+a.rotary._rotate_half(z)*si for z in [q,k]]
        if n: k,u=[torch.cat([old,new],dim=2) for old,new in zip(cache[i],(k,u))]
        cache[i]=(k,u)
        mask=torch.ones((q.shape[2],k.shape[2]),dtype=torch.bool).tril(n) if n and q.shape[2]>1 else None
        z=sdpa(q,k,u,is_causal=(n==0),attn_mask=mask)
        x=x+a.out_proj(z.transpose(1,2).reshape_as(x))
        x=x+b.ffn(b.norm2(x))
    return x
def extend(cache,N):
    for i,p in cache.items():cache[i]=tuple(x.repeat_interleave(N,0) for x in p)
@torch.inference_mode()
def generate(m,t,X,st,N=8,H=22,check=False):
    mu=X.mean(1,keepdims=True);s=X.std(1,keepdims=True)+1e-5
    x=torch.from_numpy(((X-mu)/s).clip(-5,5))
    stamps=torch.from_numpy(st)
    b,L,_=x.shape
    src=t.encode(x,half=True); z=m.embedding(src)+m.time_emb(stamps[:,:L])
    cache={}; ctx=m.norm(inc(m.transformer,z,cache))
    extend(cache,N)
    # The upstream dependency layer has a single query with RoPE position 0.
    # Both cross-attention rotations are therefore identity. Reuse projected K,V.
    dep=m.dep_layer;a=dep.cross_attn
    k,v=[heads(a,f(ctx)).repeat_interleave(N,0) for f in (a.k_proj,a.v_proj)]
    last=ctx[:, -1:].repeat_interleave(N,0)
    if check: history=[f.repeat_interleave(N,0) for f in src]
    generated=[];maxdelta=0.
    for i in range(H):
        l=m.head(last)[:,0]
        u=sample_from_logits(l,1.,0,.9)
        q=heads(a,a.q_proj(m.embedding.emb_s1(u)))
        aa=sdpa(q,k,v).transpose(1,2).reshape_as(last)
        l2=m.head.cond_forward(dep.norm(last+a.out_proj(aa)))[:,0]
        if check:
            lref,cref=m.decode_s1(*history,stamps[:,:L+i].repeat_interleave(N,0))
            l2ref=m.decode_s2(cref,u)
            for x1,x2 in [(l,lref[:,-1]),(l2,l2ref[:,-1])]:
                maxdelta=max(maxdelta,(x1-x2).abs().max().item())
                torch.testing.assert_close(x1,x2,atol=2e-4,rtol=2e-5)
        w=sample_from_logits(l2,1.,0,.9)
        generated.append([u,w])
        if check:history=[torch.cat((j,r),1) for j,r in zip(history,(u,w))]
        if i+1<H:
            z=m.embedding([u,w])+m.time_emb(stamps[:,L+i:L+i+1]).repeat_interleave(N,0)
            last=m.norm(inc(m.transformer,z,cache))
            k,v=[torch.cat([old,heads(a,f(last))],2) for old,f in zip((k,v),(a.k_proj,a.v_proj))]
    gen=[torch.cat([g[j] for g in generated],1) for j in [0,1]]
    # Decode the generated OHLCV tokens conditional on the same initial prefix.
    dc={}
    inc(t.decoder,t.post_quant_embed(t.indices_to_bits(src,True)),dc)
    extend(dc,N)
    y=t.head(inc(t.decoder,t.post_quant_embed(t.indices_to_bits(gen,True)),dc))
    if check:
        y0=t.decode(history,half=True)[:,-H:]
        torch.testing.assert_close(y,y0,atol=1.e-4,rtol=2.e-5)
        print('max_abs_logit',maxdelta,'max_abs_decode',float((y-y0).abs().max()),flush=True)
    return y.numpy().reshape(b,N,H,6)*s[:,None]+mu[:,None]
def test():
    m,t=load();torch.manual_seed(197503)
    x=np.random.default_rng(77).normal(size=(3,64,6)).astype('f')
    st=np.zeros((3,86,5),np.float32);st[:,:,2]=np.arange(86)%5;st[:,:,3]=1+np.arange(86)%28;st[:,:,4]=3
    generate(m,t,x,st,2,22,True)
    torch.manual_seed(222)
    y=generate(m,t,x,st,2,5)
    mu=x.mean(1,keepdims=True);s=x.std(1,keepdims=True)+1e-5
    torch.manual_seed(222)
    ref=auto_regressive_inference(t,m,torch.tensor((x-mu)/s),torch.tensor(st[:,:64]),torch.tensor(st[:,64:69]),2048,5,top_p=.9,sample_count=2)[:,-5:]*s+mu
    print('max_abs_reference',abs(ref-y.mean(1)).max(),flush=True)
    np.testing.assert_allclose(ref,y.mean(1),atol=.0002,rtol=.00002)
def run():
    m,t=load()
    with np.load('private/features.npz') as z:X=z['x'];st=z['stamp']
    paths=[];start=time.time()
    for i in range(0,len(X),32):
        torch.manual_seed(197501+i)
        y=generate(m,t,X[i:i+32],st[i:i+32])
        paths.append(y[:,:,:,0].copy())
        if i%320==0:print(i,len(X),round(time.time()-start,1),flush=True)
    v=np.concatenate(paths)
    assert np.isfinite(v).all() and (v>0).all(), (v.min(),(v<=0).sum())
    np.save('private/kronos.npy',v)
if __name__=='__main__':(test if 'test' in sys.argv else run)()
