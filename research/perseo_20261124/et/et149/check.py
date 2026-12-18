from online import *
def verify(m):
    d=inputs(m);day=d['day'];T,N=d['mask'].shape
    panel=np.load(P/(m+'_panel.npz'));f=panel['feat'];phase=panel['phases']
    _,y,ok=target(d,5)
    reg=pd.read_csv(O/(m+'_episodes.csv.gz'))
    for tag,b in zip(tags,bits):
        h=reg[(reg.tag==tag)&reg.verified]
        for a in range(1,4):
            expected=(h.hit_days>=a).sum() if a<3 else (h.hit_days-2).clip(lower=0).sum()
            assert expected==((phase[:,:,a]&b)>0).sum()
    a=np.load(P/(m+'_archive.npz'));al=a['alarms']
    assert np.array_equal(al[:,:,0],np.load(O/(m+'_alerts.npz'))['5'])
    assert np.array_equal(a['trace'],np.load(O/(m+'_trace.npz'))['5'])
    for k in range(1,6):assert not (al[k:,:,-1]&al[:-k,:,-1]).any()
    assert not (al&~d['risk'][:,:,None]).any()
    s={k:a[k+'2025'] for k in initial()}
    until=a['until_before2025']
    # reconstruct cooldown from first five preceding sessions
    until=np.zeros((N,13),int)
    first=np.flatnonzero(day>='2026')[0]
    for t in range(first-5,first):until=np.where((al[t,:,-1,None]&bits)>0,t+6,until)
    scores=np.load(P/(m+'_scores.npy'),mmap_mode='r')
    cursor=sum(map(len,d['rows'][:first]))
    for t in range(first,T):
        train(s,d,f,y,ok,t-6)
        j=d['rows'][t]
        if len(j):
            p=preds(s,d,f,t)
            assert np.array_equal(p.transpose(1,0,2).astype('f'),scores[cursor:cursor+len(j)])
            cursor+=len(j)
            ab=((al[t,j,9,None]&bits)>0)&(p[-1]>=.3)&(until[j]<=t)
            assert np.array_equal(ab,(al[t,j,-1,None]&bits)>0)
            until[j]=np.where(ab,t+6,until[j])
    for k,v in s.items():assert np.array_equal(v,a[k+'2026'])
    assert np.array_equal(until,a['until']) or np.array_equal(until>T-1,a['until']>T-1)
    assert np.array_equal(s['tab'],np.load(O/(m+'_states.npz'))['h5_2026'])
    whole=s['tab'][offset[-1]:]
    for key,index in [('tree',leaf),('nb',(grid+offs).T)]:
        total=np.zeros_like(s[key])
        for ix in index:np.add.at(total,ix,whole)
        assert np.array_equal(total,s[key])
    for t in range(0,T,20):
        n=(al[t,:,:,None]&bits>0).sum(0)
        assert np.all(n[:10]==n[0]) and np.all(n[10:12]==n[12:14])
    print(m,'ok',flush=True)
    return [m,len(reg),first,T-first,s['tab'][0,:,0].sum(),True,True,True]
if __name__=='__main__':
    with ProcessPoolExecutor(3) as pool:r=list(pool.map(verify,markets))
    write(pd.DataFrame(r,columns='m episodes previous resumed labels batch_equal state_equal scores_equal'.split()),'audit')
