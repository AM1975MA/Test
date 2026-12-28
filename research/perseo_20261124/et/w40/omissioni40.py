"""Omissioni a calendario invariato. A t si ramifica il conto prima degli ordini e si rivalutano le scelte successive."""
from estensione40 import *
import inspect
def crea():
    env=dict(e.__dict__)
    exec(inspect.getsource(e.motore).rsplit('return old.mot.mot.build(src)',1)[0]+'return src',env)
    src=env['motore']()
    more=inspect.getsource(core.build39).split('changed="""')[1].split('"""')[0].split('\n',1)[1]
    mark='            dist.states[k]='
    j=src.index('\n',src.index(mark))
    return old.mot.mot.build(src[:j]+'\n'+more+src[j:])
engine=crea()
def ramo(m,plan,ix,end):
    org,opt,oth,extra=plan
    pl=copia(org);ids,wt,mode,br,cp,shock,mm,shift=pl
    dist=old.mot.mot.Distanza(m,pl,np.zeros(end+1,bool))
    dist.rinvio=np.zeros(end,int);dist.mark=np.full(end,-1,int)
    dist.mark[ix]=np.arange(len(ix));dist.until=np.minimum(ix+5,np.r_[ix[1:],end])
    dist.acts=np.zeros(len(ix),np.uint8);dist.bits=np.zeros(len(ix),np.uint8)
    dist.options=opt.copy();dist.other=oth;dist.extra=extra
    dist.begin=0;dist.snap=None;dist.states={};dist.is_review=np.zeros(end+1,bool);dist.is_review[ix]=True
    def sim(u):
        return engine(m,ids,wt,mode,dist,cp,0,u,1,15,10,1,.10,shock)[:2]
    v,f=sim(end);act=dist.acts.copy();bits=dist.bits.copy();final=copia(pl)
    def senza(group,u,check=False):
        a=ix[group[0]];dist.begin=a;dist.snap=dist.states[a]
        for j in (0,1,6,7):pl[j][a:u]=org[j][a:u]
        dist.acts.fill(0);dist.options[group]=0
        vx,fx=sim(u)
        assert not dist.acts[group].any()
        assert np.array_equal(vx[:2],v[a:a+2])
        assert np.array_equal(fx[fx['day']==a],f[f['day']==a])
        if check:
            vr,fr,_,_,_,_,_=simulate(m,(org,dist.options,oth,extra),ix,end,mask)
            np.testing.assert_equal(vr[a:u+1],vx);np.testing.assert_equal(fr[(fr['day']>=a)&(fr['day']<u)],fx)
        dist.options[group]=opt[group]
        for j in (0,1,6,7):pl[j][a:]=final[j][a:]
        return np.r_[v[:a],vx],fx
    return v,f,act,bits,senza
def single(pair):
    global mask
    g,m=pair;z,ps,ix,alt,base,fore=prep(g,m);mo=z['mo'];end=mo[-1];days=pd.DatetimeIndex(z['dates']);mask=z['keep']
    levels=[];events=[];checks=[]
    for tag in ['QUALITA','PRUDENTE','NEUTRA']:
        op=altro(fore[4],0,0,tag) if tag=='NEUTRA' else scelta(fore[4],*cfg[fixed[tag],3:])
        pl=ps[4];other=alt[:,0];args=(pl,op,other,np.zeros(len(ix),int))
        v,f,act,bits,senza=ramo(m,args,ix,end)
        v0,f0,_,_,aa,bb,_=simulate(m,args,ix,end,mask)
        for x,y in zip((v,f,act,bits),(v0,f0,aa,bb)):np.testing.assert_equal(x,y)
        h=hashlib.sha256(v.tobytes()+f.tobytes()).hexdigest()
        if tag!='NEUTRA':assert h==prior.loc[m,g,tag]
        active=np.flatnonzero(act);units={};cache={};replay=0
        for i in active:
            date=str(days[ix[i]].date())
            units[('revisione',date)]=[i]
            if tag=='QUALITA':
                for label,len0 in [('mese',7),('anno',4)]:units.setdefault((label,date[:len0]),[]).append(i)
        tab=metric(np.stack([v,base[4],base[0]]),days)
        trials={0,len(units)//2,len(units)-1}
        for j,((kind,date),block) in enumerate(units.items()):
            key=tuple(block);i=block[0];t=ix[i];k=t+1;val=t+8
            if key not in cache:
                bound=end if tag=='QUALITA' else min(val,end)
                vx,fx=senza(block,bound,j in trials);replay+=int(j in trials)
                cache[key]=metric(vx,days) if tag=='QUALITA' else {}
                if len(block)==1:
                    c,role=divmod(int(act[i])-1,4);who=pl[0][t,c];altid=other[i]
                    assert role in (1,3) and not ((bits[i]>>c)&1)
                    assert f['qty'][(f['day']<t)&(f['id']==who)].sum()==0
                    stop=min(t+5,ix[i+1] if i+1<len(ix) else end-1,val-1)
                    def buy(x,a):return int(((x['day']>=k)&(x['day']<=stop)&(x['id']==a)&(x['qty']>0)).any())
                    def fee(x):return x['fee'][(x['day']>=k)&(x['day']<val)].sum()
                    R=(v[val]-vx[val])/v[k]*1e4 if val<=end else np.nan
                    cost=(fee(f)-fee(fx))/v[k]*1e4 if val<=end else np.nan
                    origin=buy(f,who);skipped=buy(fx,who)
                    events.append([m,g,tag,date,'E' if role==1 else 'L',int(val<=end),who,altid,origin,skipped,int(skipped and not origin),
                           buy(f,altid),fore[4,0,i,c,int(role==1)],fore[4,1,i,c,int(role==1)],max(5.,fore[4,2,i,c,1]*.10),R,cost])
            if tag=='QUALITA':
                row=dict(area=m,gruppo=g,metodo=tag,livello=kind,unita=date,segnali=len(key))
                for name,val0 in cache[key].items():
                    full,rel,bp=tab[name]
                    row.update({name:val0,'vsRel_'+name:val0-rel,'vsBP_'+name:val0-bp,'contributo_'+name:full-val0})
                levels.append(row)
        checks.append([m,g,tag,len(active),len(units),len(cache),replay,h])
    print(m,g,len(events),len(levels),flush=True)
    return levels,events,checks
if __name__=='__main__':
    prior=pd.read_csv(Q/'universi.csv.gz').query('scenario=="cap_rit"').set_index(['area','gruppo','metodo']).impronta
    levels,events,checks=zip(*batch(single))
    if not sys.argv[1:]:
        priv('omissioni',sum(levels,[]))
        priv('eventi',pd.DataFrame(sum(events,[]),columns='area gruppo metodo data azione maturo id alt comprato senza evitato nuova grezzo stima soglia effetto spesa'.split()))
        priv('conferme',pd.DataFrame(sum(checks,[]),columns='area gruppo metodo segnali omissioni ricalcoli replay impronta'.split()))
