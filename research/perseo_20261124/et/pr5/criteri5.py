from base5 import *
from functools import lru_cache
import re
PROVE=['G','E','D','ED'];TAG=['G6B','WB']+PROVE+['INV','CAS']
# Classi indicative lette da W17. Il dubbio non vale come corrispondenza.
region={
'USA':r'usa|us|united states|s p 500|dow jones industrial average|russell 2000|nasdaq 100',
'EMU':r'eurozone|euro stoxx|emu|euro area',
'EUROPA':r'europe|european|stoxx 600',
'CINA':r'china|chinese',
'WORLD':r'world|global|developed markets',
'ACWI':r'acwi|all country',
'EM':r'emerging markets|emerging|em',
'GER':r'germany|dax|mdax|sdax','JPN':r'japan|nikkei 225|topix','BRA':r'brazil','IND':r'india',
'GBR':r'united kingdom|uk|ftse 100','ITA':r'italy|ftse mib','FRA':r'france|cac 40',
'KOR':r'korea','TWN':r'taiwan','CHE':r'switzerland|swiss','ESP':r'spain|ibex 35'}
sector={
'IND':r'industrials|industrial goods services|industrial goods and services|industrial sector',
'TEC':r'information technology|technology|tech','COM':r'communication services|telecommunications|telecom',
'ENE':r'energy|oil gas|oil and gas','FIN':r'financials|financial services','BANK':r'banks|banking',
'HEALTH':r'health care|healthcare','CONS':r'consumer discretionary|consumer cyclical',
'FOOD':r'consumer staples|consumer non cyclical','INS':r'insurance','UTIL':r'utilities',
'MAT':r'basic resources|materials','REAL':r'real estate|reit|reits',
'CYBER':r'cybersecurity|cyber security','ROBO':r'robotics|automation','SEMI':r'semiconductors|semiconductor',
'SOLAR':r'solar','CLEAN':r'clean energy|alternative energy|renewable energy',
'GOLD':r'gold miners|gold producers|pure gold mine|commodity producers gold',
'MINE':r'mining|miners','BLOCK':r'blockchain|digital assets'}
style={
'SMALL':r'small cap|smallcap|russell 2000|sdax','MID':r'mid cap|midcap|mdax',
'LARGE':r'large cap|large|largecap','DIV':r'dividend|dividends','GROWTH':r'growth',
'VALUE':r'value','EQUAL':r'equal weight|equal weighted','MOM':r'momentum','QUALITY':r'quality',
'MIN':r'minimum volatility|low volatility','ESG':r'esg|sri|climate|low carbon|ctb|pab'}
def has(s,pat):return re.search(r'\b(?:'+pat+r')\b',s) is not None
def hits(s,table):return tuple(k for k,v in table.items() if has(s,v))
@lru_cache(None)
def label(raw):
    s=re.sub('[^a-z0-9]+',' ',raw.split('|')[0].lower()).strip()
    if has(s,r'hedged|leveraged|daily|short|inverse|swaption|covered call|buywrite|ex|except|bond|bonds|sovereign|corporate|government|credit|treasury|treasuries|gilt|debt|iboxx|maturity|aggregate|high yield|commodity|futures|overnight|cash|currency|physical|options|inflation|convertible|duration|eonia|estr|money market|factor mix|mlp'):return None
    r=hits(s,region);z=hits(s,sector);f=hits(s,style)
    if len(r)!=1:return None
    if 'SOLAR' in z or 'CLEAN' in z:z=tuple(k for k in z if k!='ENE')
    if 'GOLD' in z:z=tuple(k for k in z if k!='MINE')
    if len(z)>1:return None
    if not z:
        if not re.fullmatch(r'(?:(?:msci|ftse) )?(?:china|brazil|usa|europe|world|emu|japan|india|emerging markets|korea|taiwan|switzerland|euro stoxx|dax|s p 500|russell 2000|stoxx europe 600)(?: small cap| mid cap| equal weight| esg| net| total return| index| nr| tr)*',s):return None
        z=('AMPIO',)
    return r,z,f
def rank(x):
    x=np.array(x,float);good=np.isfinite(x);a=x[good];r=np.full(len(x),.5)
    if len(a)>1:
        r[good]=((a[:,None]>a).sum(1)+.5*((a[:,None]==a).sum(1)-1))/(len(a)-1)
    return r
def choose(e,t,j,cand,cap,corr,dev,idx,rule,steps,val):
    cols=cand[idx];same=e['family'][cols]==e['family'][j]
    src=e['classes'][j]
    approx=np.array([src is not None and src==e['classes'][i] for i in cols])
    eq=np.where(same,1.,np.where(approx,.5,0.))
    good={'G':same,'E':eq>0,'ED':eq>0}.get(rule,np.ones(len(idx),bool))
    work=np.flatnonzero(good)
    ref=np.argmin(dev[idx])
    p=e['r'][t-21:t,cols].sum(0)-e['r'][t-21:t,j].sum()
    start=max(1,t-252)
    ar=e['r'][start:t,cols]
    valid=np.isfinite(ar)
    cs=np.vstack([np.zeros((1,len(cols))),np.cumsum(np.nan_to_num(ar),axis=0)])
    ns=np.vstack([np.zeros((1,len(cols))),np.cumsum(valid,axis=0)])
    eligible=(ns[21:]-ns[:-21])==21
    ups=((cs[21:]-cs[:-21])>=np.log1p(.1))&eligible
    n=eligible.sum(0);freq=np.divide(ups.sum(0),n,out=np.full(len(cols),np.nan),where=n>=126)
    score=np.full(len(cols),np.nan);sel=None
    if len(work):
        score[work]=(eq[work]+rank(-dev[idx[work]])+rank(cap[cols[work]])+rank(p[work])+rank(freq[work]))/5
        if rule=='CAS':sel=np.random.default_rng([20270102,t,int(j)]).choice(work)
        elif rule in ('D','ED','INV'):
            sel=work[np.lexsort((cols[work],dev[idx[work]],(1 if rule=='INV' else -1)*score[work]))[0]]
        else:sel=work[np.argmin(dev[idx[work]])]
    steps.append(dict(t=int(t),orig=int(j),alt=-1 if sel is None else int(cols[sel]),ref=int(cols[ref]),n=len(idx),admit=len(work),same=int(same.sum()),compat=int((eq>0).sum()),classe=-1 if sel is None else eq[sel],classeWB=eq[ref],n_freq=int((n>=126).sum()),storia=0 if sel is None else n[sel],freq=np.nan if sel is None else freq[sel],score=np.nan if sel is None else score[sel],mom=np.nan if sel is None else p[sel],correl=np.nan if sel is None else corr[idx[sel]],rapporto=np.nan if sel is None else cap[cols[sel]]/val))
    return None if sel is None else idx[sel]
def make_env(e):
    market(e);e['classes']=[label(str(f)) for f in e['meta'].family];return e
def names(e,g,ids,w,z,full=False):
    base=load(file(e,g));sel=picker(choose);sets={'G6B':ids};logs={}
    for k in TAG[1:]:
        steps=[];plan,events=sel(e,g,ids,w,z,base,k,steps)
        if k=='WB':np.testing.assert_array_equal(plan,load(file(e,g,'liq'))['alternative'])
        if full:
            for t in (117,392,814,1270,len(ids)-5):
                pre={h:(e[h][:t] if h in ('r','cnt','op','ok','med','days') else e[h]) for h in ['op','med','days','r','cnt','ok','family','classes','meta','m','bm']}
                other,_=sel(pre,g,ids[:t],w[:t],z[:t],{'c1':base['c1'][:t]},k,[])
                np.testing.assert_array_equal(other,plan[:t])
        sets[k]=plan;logs[k]=steps
    return sets,logs
