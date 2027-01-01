from tabelle import *
r=read('tenuta');m=read('mesi_E')
s=r[(r.capitale==10000)&(r.eta==0)]
t=[];peaks=[]
for x in s.itertuples():
    b=m[(m.area==x.area)&(m.scenario==x.scenario)&(m.regola==x.regola)&(m.esecuzione=='9600')&(m.ingresso==x.ingresso)]
    assert len(b)==22
    p=b.proprio==1 if x.area=='EU' else b.forte==1
    o=b[~p];n=o[o.cambio==0]
    cp=lambda v:100*((1+v/100).prod()-1) if len(v) else np.nan
    assert abs(cp(o.r_pct)-x.comp_alt)<1e-8
    for v in b[p].itertuples():
        peaks.append(dict(area=x.area,scenario=x.scenario,mese=v.mese,cambio=v.cambio,TC13=v.r_pct,Z=v.Z_pct,differenza=v.vsZ_pp,scarto_Z96=v.vsZmod_pp))
    t.append(dict(area=x.area,scenario=x.scenario,regola=x.regola,cambi=x.cambi,saldo=x.saldo,Z=x.saldo_Z,vsI150=x.vsI,vsZ96=x.vsZmod,
        calendario='proprio' if x.area=='EU' else 'c1',n_ord=len(o),ordinari=x.comp_alt,ordZ=x.comp_Z,ordF8=x.comp_F8,ordSotto=(o.vsZ_pp< -1e-8).sum(),ordinari_senza_mesi_di_cambio=cp(n.r_pct),Z_senza_mesi_di_cambio=cp(n.Z_pct),
        scarto_senza_mesi_di_cambio=cp(n.r_pct)-cp(n.Z_pct),n_picchi=p.sum(),picchi=cp(b[p].r_pct),picchiZ=cp(b[p].Z_pct),picchiSotto=int((b[p].vsZ_pp< -1e-8).sum()) if p.any() else np.nan,
        meno=x.min_pp,calo=x.dd,stallo=x.stallo))
save(pd.DataFrame(t),'confronto')
save(pd.DataFrame(peaks),'picchi')
