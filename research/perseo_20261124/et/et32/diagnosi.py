from base import *
def bands(cols,rows,tag):
    a=np.stack(cols,axis=1)
    assert np.isfinite(a).all()
    res=[]
    for b in [3,6,12]:
        for rec,(center,lo,hi) in zip(rows,boot(a,b)):
            res.append(dict(**rec,block=b,est=center,lo=lo,hi=hi))
    save(res,tag)
def descriptive():
    a=get('episodi')
    assert len(a)==1914 and a.prefix_error.max()<1.e-6
    g=[];details=[];conds=[]
    for m in M:
        sub=a.query('market==@m')
        ref=sub[sub.rule=='Solo'].set_index('month').sort_index()
        for rule in POL:
            z=sub[sub.rule==rule].set_index('month').sort_index()
            delta=z.simple-ref.simple;floor=z.minimum-ref.minimum
            for period,mask in [('2022',ref.index>='2022-01'),('2024',ref.index>='2024-01')]:
                x=delta[mask];d=floor[mask];neg=ref.minimum[mask]<-.05;gain=ref.simple[mask]>0
                g.append(dict(market=m,rule=rule,start=int(period),months=len(x),ret=x.mean(),minimum=d.mean(),
                  positive=(x>1e-10).sum(),protect=(d>1e-10).sum(),hurt=(d< -1e-10).sum(),equal=(abs(d)<=1e-10).sum(),
                  deep_n=neg.sum(),deep_floor=d[neg].mean(),deep_ret=x[neg].mean(),up_n=gain.sum(),up_ret=x[gain].mean(),
                  orders=z.orders[mask].mean(),max_loss=x.min(),max_gain=x.max(),cost=(z.cost[mask]-ref.cost[mask]).mean()))
            if rule=='E14':
                for mo in ref.index:
                    details.append(dict(market=m,month=mo,solo=ref.simple[mo],e14=z.simple[mo],delta=delta[mo],low_solo=ref.minimum[mo],low_e14=z.minimum[mo],floor=floor[mo],raw_gap=ref.raw_gap[mo]))
    save(g,'valore');save(details,'dettaglio')
def predictive():
    pred=get('previsioni');cols=[];rows=[];details=[]
    for m in M:
        z=pred[pred.market==m]
        for name,label,b0,truth,flag in [('Rendimento','ret','ret_base','ret_real',False),('Protezione','min','min_base','min_real',False),
                        ('Favorito','p_fav','p_fav_base','win_fav',True),('Solo','p_solo','p_solo_base','win_solo',True)]:
            v=z[z.j==0] if flag else z[z.j!=1]
            v=v.copy()
            v['mod']=(v[label]-v[truth])**2;v['base']=(v[b0]-v[truth])**2
            assert np.isfinite(v['base']).all()
            err=v.groupby('month')[['mod','base']].mean()
            skill=(err.base-err['mod'])/err.base.mean()
            cols.append(skill.values)
            rows.append(dict(market=m,measure=name,primary=err['mod'].mean(),reference=err.base.mean(),n=len(v),
             direction=((v[label]>.5)==(v[truth]>0)).sum() if flag else np.nan,
             reality=v[truth].mean() if flag else np.nan,avg=v[label].mean() if flag else np.nan))
            if flag:
                for t,b in [('bassa',v[label]<.4),('centrale',v[label].between(.4,.6)),('alta',v[label]>.6)]:
                    a=v[b];details.append(dict(market=m,measure=name,category=t,n=len(a),forecast=a[label].mean(),
                       realized=a[truth].mean(),wins=a[truth].sum(),brier=a['mod'].mean()))
    save(details,'calibrazione')
    bands(cols,rows,'capacita')
def economics():
    a=get('conti');v=get('mensili')
    b=v.query('start==2024 and scenario=="base"').pivot(index='month',columns=['market','rule'],values='logret')
    cols=[];rows=[]
    for m in M:
        for alt in ['E14','Solo','Storico']:
            x=b[m,'Margine']-b[m,alt]
            cols.append(12*x.values);rows.append(dict(market=m,reference=alt,positive=(x>1.e-9).sum(),trim3=x.sort_values().iloc[:-3].sum()))
    bands(cols,rows,'bande')
    agg=[]
    for key,sub in v.groupby(['market','start','rule','scenario']):
        for y,h in sub.groupby(sub.month.str[:4]):
            agg.append(dict(zip(['market','start','rule','scenario'],key),year=y,months=len(h),ret=np.expm1(h.logret.sum())))
    save(agg,'annuali')
    rot=get('rotazioni')
    plan=get('piani').query('start==2024 and first')
    out=[]
    for m in M:
        u=a.query("market==@m and start==2024 and scenario=='base'").set_index('rule')
        sel=u.loc['Margine']
        p=plan.query('market==@m and rule=="Margine"')
        tr=rot[rot.market==m]
        assert len(tr)==33 and len(p)==34
        hist=get('scelte').query("model=='Margine' and market==@m")
        out.append(dict(market=m,avg_a=p.a.mean(),avg_b=p.b.mean(),avg_c=p.c.mean(),single=(p.a==1).sum(),pair=((p.b>0)&(p.c==0)).sum(),three=(p.c>0).sum(),
          default=(hist.choice=='E14').sum(),checks=(hist.proposed!=hist.choice).sum(),hits=(hist.real_edge>1.e-10).sum(),losses=(hist.real_edge< -1.e-10).sum(),
          beats=(sel.cagr>tr.cagr).sum(),ties=(abs(sel.cagr-tr.cagr)<1.e-9).sum(),rotmedian=tr.cagr.median(),rotbest=tr.cagr.max(),
          versus_static=sel.cagr-u.loc['Statico','cagr'],versus_cash=sel.cagr-u.loc['Cash','cagr']))
    save(out,'momento')
if __name__=='__main__':descriptive();predictive();economics()
