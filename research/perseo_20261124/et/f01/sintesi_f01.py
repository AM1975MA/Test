from archivi_f01 import *
slots=['SOLO1','SOLO2','TUTTO1','TUTTO2','PARI']
keys=['CAGR','maxDD','Calmar','Sortino']
def metric(v,d):
    r=v[:,1:]/v[:,:-1]-1
    g=100*np.expm1(np.log(v[:,-1]/v[:,0])*365.2425/(d[-1]-d[0]).days)
    dd=100*np.expm1((np.log(v)-np.maximum.accumulate(np.log(v),axis=-1)).min(1))
    return np.stack((g,dd,-g/dd,r.mean(1)*np.sqrt(252)/np.sqrt((np.minimum(0,r)**2).mean(1))),axis=1)
def compare(t,sets):
    out=[]
    for label,typ,a,b in sets:
        x=t.loc[a].reindex(G)[keys];y=t.loc[b].reindex(G)[keys]
        z=(x-y).values;assert z.shape==(31,4) and np.isfinite(z).all(),(a,b)
        h=z[1:,-2:]
        up=(h>1.e-9).all(1).sum();dn=(h< -1.e-9).all(1).sum();eq=(abs(h)<=1.e-9).all(1).sum()
        out.append([label,typ,a,b,*z[0],*np.median(z[1:],0),up,dn,eq,30-up-dn-eq])
    return out
cols=['domanda','regola','metodo','base',*keys,*['med_'+k for k in keys],'entrambi','peggio','pari','misti']
fiss={'attiva':('QUALITA','RELATIVA'),'calibra':('QUALITA','GREZZA'),'soglia20':('FISSA20','FISSA5'),
 'errore':('QUALITA','FISSA5'),'errore20':('QUALITA','FISSA20'),'attesa':('QUALITA','SENZA_L'),'prudenza':('PRUDENTE','QUALITA'),
 'ingresso':('QUALITA','SOLO_L'),'rango':('RANGO','QUALITA'),'esposizione':('QUALITA','BASE_BP'),
 'stop':('STRETTO','QUALITA'),'rientro':('RIENTRO','QUALITA'),'soloE':('SENZA_L','RELATIVA'),'soloL':('SOLO_L','RELATIVA')}
pairs=[]
for k,(a,b) in fiss.items():
    pairs.extend([(k,'fisso',a,b),(k,'trasferito',k+'_T',k+'_0'),(k,'riesame',k+'_1',k+'_0'),(k,'solo_riesame',k+'_1',k+'_T')])
for j in slots:
    for s,t in zip('FTR',['fisso','trasferito','riesame']):
        pairs.append((j,t,j+'_'+s,'COPPIA_'+('R' if s=='T' else s)))
    pairs.append((j,'solo_riesame',j+'_R',j+'_T'))
pairs.extend([('giorno','fisso','C_GIORNO','RELATIVA'),('giorno','trasferito','C_TRASF','C_BASE_R'),('giorno','riesame','C_GIORNO_R','C_BASE_R'),('giorno','solo_riesame','C_GIORNO_R','C_TRASF')])
for k in ['RELATIVA','SOLO_E','QUALITA','LIBERA','C_GIORNO','B_ZERO','attiva_1','COPPIA_R','PARI_R','TUTTO1_R']:
    pairs.append(('BP','diretto',k,'BP'))
for a,b in [('SOLO_E','RELATIVA'),('B_ZERO','QUALITA'),('QUALITA','SOLO_E'),('RIENTRO','C_GIORNO')]:pairs.append(('incremento','diretto',a,b))
if __name__=='__main__':
    rows=[];sens=[];paths=[];controllers=[]
    for g,m in U:
        x=pd.read_csv(Q/f'ord_{g}_{m}.csv')
        with np.load(Q/f'dati_{g}_{m}.npz') as ar:
            d=pd.DatetimeIndex(ar['days']);mo=ar['mo'];v=ar['operativi'];nm=ar['nomi_operativi'].tolist()
            for k,dev in zip(['COPPIA']+slots,ar['slot_sel']):
                controllers.append([m,g,k,*np.bincount(dev[25:],minlength=8)])
            assert np.array_equal(v[nm.index('COPPIA_F')],v[nm.index('BP')])
            assert np.array_equal(v[nm.index('COPPIA_R')],v[nm.index('attiva_0')])
            for start,end,period in [(0,82,'82'),(25,82,'57'),(0,48,'2020-23'),(48,82,'2024-26')]:
                L,R=mo[start],mo[end]
                vals=metric(v[:,L:R+1],d[L:R+1])
                for name,line in zip(nm,vals):paths.append([m,g,period,name,*line])
                if start==0 and end==82:
                    z=x.query('scenario=="cap_rit"').set_index('metodo')
                    np.testing.assert_allclose(vals[-18:],z.loc[nm[-18:],keys],atol=2.e-8,rtol=0.)
            with np.load(Q/f'varia_{g}_{m}.npz') as b:
                xx=metric(b['v'],d)
                for j,(k,y) in enumerate(zip(b['names'],xx)):sens.append([m,g,['inizio','centro','fine'][j//12],k,*y])
        rows.append(x)
    a=pd.DataFrame(paths,columns=['area','gruppo','periodo','metodo',*keys])
    prv('percorsi',a)
    res=[]
    for (m,per),group in a.groupby(['area','periodo']):
        t=group.set_index(['metodo','gruppo']).sort_index()
        for r in compare(t,pairs):res.append([m,per,*r])
    df=pd.DataFrame(res,columns=['area','periodo',*cols])
    save('confronti',df[df.periodo=='82']);save('periodi',df[df.periodo!='82'])
    save('scelte',pd.DataFrame(controllers,columns=['area','gruppo','metodo']+['assetto_'+str(i) for i in range(8)]))
    allx=pd.concat(rows)
    ext=read('operativita')
    ids=['area','gruppo','scenario','metodo']
    union=pd.concat([allx,ext],ignore_index=True)
    assert not union.duplicated(ids).any()
    central=a.query("periodo=='82'").merge(union.query("scenario=='cap_rit'"),on=['area','gruppo','metodo'],suffixes=('_v',''))
    assert len(central)==len(a)/4
    np.testing.assert_allclose(central[keys],central[[k+'_v' for k in keys]],rtol=0.,atol=2.e-8)
    save('cataloghi',union.query("gruppo=='FULL'").drop(columns=['impronta']))
    tests=[]
    for (m,sc),part in union.groupby(['area','scenario']):
        tt=part.set_index(['metodo','gruppo']).sort_index()
        for r in compare(tt,[p for p in pairs if p[2] in tt.index.levels[0] and p[3] in tt.index.levels[0]]):
            tests.append([m,sc,*r])
    save('stress',pd.DataFrame(tests,columns=['area','scenario',*cols]))
    tab=pd.DataFrame(sens,columns=['area','gruppo','omissione','metodo',*keys])
    check=read('riesame')
    np.testing.assert_allclose(tab[keys],check[keys],rtol=0.,atol=2.e-8)
    sets=[('attiva','riesame','attiva_1','attiva_0'),('rientro','riesame','rientro_1','rientro_0'),('libera','riesame','LIBERA','attiva_0'),('alternativa','riesame','soloE_1','attiva_0')]+[(k,'riesame',k,'COPPIA') for k in slots]
    vals=[]
    for (m,h),part in check.groupby(['area','omissione']):
        for row in compare(part.set_index(['metodo','gruppo']).sort_index(),sets):vals.append([m,h,*row])
    save('perturbazioni',pd.DataFrame(vals,columns=['area','omissione',*cols]))
    save('riesame_cataloghi',check[check.gruppo=='FULL'])
    p=read('pbo');x=p.query("gruppo!='FULL'")
    save('pbo_meta',x.groupby(['area','famiglia','tecnica','blocchi','criterio']).agg(valutabili=('sotto','count'),mediana=('sotto','median'),q25=('sotto',lambda x:x.quantile(.25)),q75=('sotto',lambda x:x.quantile(.75)),med_pari=('pari','median')).reset_index())
    pr=read('probabilita')
    save('probabilita_meta',pr.query("gruppo!='FULL' and famiglia=='conto' and metodo=='BP'").groupby(['area','mesi'])[['Sharpe','PSR','DSR_eff','DSR_attivo','DSR_nom','DSR_nom_HAC']].median().reset_index())
    print('Conti verificati',len(central),'diagnosi interne',len(tab),'pbo',len(p))
