from piani import *
def main():
    checks=[]
    for f in ['pannello','piani','inclinazione','attribuzione','rischio','trasferimento']:
        d=read(f)
        for k in d.columns:
            if k not in ('lo','simlo6','simlo3','simlo12','indlo6','indlo3','indlo12'):continue
            u=d[k.replace('lo','hi')]
            assert (d[k].isna()==u.isna()).all()
            assert (d[k].dropna()<=u.dropna()).all()
            checks.append(dict(file=f,test=k,n=d[k].count()))
    d=read('margine');k=read('coppia_dettaglio')
    k=k[(k.signal=='D')&(k.h=='M')&k['diff']&k.opposed]
    j=read('previsioni_comuni').query("signal=='D'")[['market','mo','hit_late','hit_recent','late']]
    d=d.merge(k,on=['market','date'],validate='1:1').merge(j,on=['market','mo'],validate='1:1')
    assert len(d)==48 and (d.A==d.a).all() and (d.B==d.b).all() and (d.prediction==d.pA).all() and (d.pA==d.pB).all()
    assert np.max(abs(d.raw-d.r))<1.e-12
    assert (d.hit==(d.prediction*d.raw>0)).all()
    lab={1:'Rialzo',-1:'Calo'}
    it={True:'Sì',False:'No'}
    data=pd.DataFrame(dict(Paniere=d.market,Decisione=d.date,Scadenza=d.end,ETF_A=d.A,ETF_B=d.B,Moto_A=d.tA.map(lab),Moto_B=d.tB.map(lab),Segno_D_A=d.sA,Segno_D_B=d.sB,Previsione_comune=d.prediction.map(lab),Rendimento_A_pct=d.rA*100,Rendimento_B_pct=d.rB*100,Rendimento_coppia_pct=d.r*100,Corretta=d.hit.map(it),Margine_A_gradi=d.mA,Margine_B_gradi=d.mB,Margine_minimo_gradi=d.margine,Barre_complete_86=d.complete.map(it),Rendimento_ritardo_pct=d.late*100,Corretta_con_ritardo=d.hit_late.map(it),Corretta_regola_3_sedute=d.hit_recent.map(it)))
    data.to_csv('Perseo_ET20_48_casi.csv',encoding='utf-8-sig',decimal=',',float_format='%.6f',sep=';',index=False)
    assert len(read('prefissi'))==72
    assert len(read('registro'))==246
    assert len(read('verifica19'))==12
    assert read('prefissi')['diff'].max()<1.e-9
    assert read('conti').err.max()<1.e-12
    assert read('incrocio').err.max()<1.e-12
    assert read('replica').maxdiff.max()<1.e-10
    save(pd.DataFrame(checks),'verifiche_intervalli.csv')
    print('Verifiche complete')
if __name__=='__main__':main()
