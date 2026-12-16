"""Run ET74 with its original calendar. Capture marginal votes before any outcomes are paired."""
from shared76 import *
import forecast as F
import base
original_fit=F.fit
original_blocks=F.blocks

def capture(i,j,f,z):
    # Reuse the exact ET74 design, including the conditional tail and fallback.
    fits=[]
    def record(*args,**kwargs):
        r=original_fit(*args,**kwargs)
        fits.append(r[:2])
        return r
    def draw(rng,n,length,reps):
        if j: rng=np.random.default_rng([761216,i,j])
        return original_blocks(rng,n,length,reps)
    try:
        F.fit=record
        F.blocks=draw
        t=F.predict(i,f,z)
    finally:
        F.fit=original_fit
        F.blocks=original_blocks
    assert len(fits)==3 and (t.fallback==0).all(), 'ET74 fallback needs a separate capture'
    prob,nd=fits[0]
    gain=fits[1][1]+fits[2][1]*t.survival.values
    assert np.array_equal(t.gain,gain[0])
    answers=[]
    for b,r in enumerate(t.itertuples()):
        p=prob[1:,b]>.5
        row=dict(mi=i,market=r.market,month=r.month,group=j)
        for tag,x,ref in [('n',nd,r.joint_direct),('d',gain,r.joint)]:
            a=x[1:,b]>0
            both=int((a&p).sum())
            assert both==ref
            for key,mask in [('both',a&p),('only_p',~a&p),('only_gain',a&~p),('neither',~a&~p)]:
                row[tag+'_'+key]=int(mask.sum())
            row[tag+'_votes']=int(a.sum())
        row['p_votes']=int(p.sum())
        row['action']=r.DUE
        row['n_action']=r.NETTO
        answers.append(row)
    return t,answers

def one(i):
    f=rd('signals',64);z=rd('segments',73)
    ref=F.origin(i).reset_index(drop=True)
    date=ref.month.iloc[0]+'-01'
    fp=f[f.mi<=i];zp=z[(z.mi<i-1)&(z.end<date)]
    rows=[]
    for j in range(10):
        t,a=capture(i,j,fp,zp)
        if not j:pd.testing.assert_frame_equal(t,ref,check_exact=True)
        for k in ['gain','p','direct']:
            np.testing.assert_allclose(t[k],ref[k],rtol=0,atol=1.e-12)
        rows+=a
    return ref,rows

def main():
    with pool(5) as w:out=list(w.map(one,range(24,82)))
    z=pd.concat([x[0] for x in out],ignore_index=True)
    pd.testing.assert_frame_equal(z,rd('forecast',73),check_exact=True)
    r=pd.DataFrame(sum([x[1] for x in out],[]))
    assert len(r)==1740 and not r.duplicated(['market','mi','group']).any()
    save(r,'votes')
    key=['market','mi','month']
    alt=r.query('group>0').groupby(key).agg(yes9=('action','sum'),min9=('d_both','min'),max9=('d_both','max')).reset_index()
    a=z.merge(r[r.group==0].drop(columns=['group','action','n_action']),on=key,validate='one_to_one').merge(alt,on=key,validate='one_to_one')
    a['p_ok']=a.p>.5
    for pre,s,g in [('n',N,'direct'),('d',D,'gain')]:
        a[s[0]]=a[g]>0
        a[s[1]]=a[s[0]]&a.p_ok
        assert np.array_equal(a[s[2]],a[s[1]]&(a[pre+'_both']>=375))
        a[pre+'_veto']=np.select([~a[s[0]],~a.p_ok,a[s[2]],(a.p_votes<375)&(a[pre+'_votes']<375),a.p_votes<375,a[pre+'_votes']<375],
                           ['margin','probability','accepted','both_fail','p_fails','gain_fails'],'only_joint')
    a['flips9']=np.where(a.DUE,9-a.yes9,a.yes9)
    assert len(a)==174 and a.notna().all().all()
    save(a,'choices')
    save(a[key+['A','B','direct','gain','p','p_votes','d_votes','n_votes','joint','joint_direct']+D+N+['d_veto','n_veto','yes9']], 'actions')
    print('ET76 exact parity, prefix checks, 10 x 500 resamples, 174 origins')
if __name__=='__main__':main()
