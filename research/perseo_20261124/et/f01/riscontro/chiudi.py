from integrale import *
key=['area','gruppo'];met=['CAGR','maxDD','Calmar','Sortino']
def cat(k):
    t=Q/(k+'.csv')
    if all((Q/(k+'_'+m+'.csv')).exists() for m in areas):
        x=pd.concat([pd.read_csv(Q/(k+'_'+m+'.csv')) for m in areas],ignore_index=True)
        save(x,k)
    return pd.read_csv(t)
def equiv(a,b,fields,comp):
    x=a.set_index(fields).sort_index();y=b.set_index(fields).sort_index()
    assert x.index.is_unique and y.index.is_unique
    z=x.loc[y.index,comp]-y[comp]
    assert np.isfinite(z).all().all()
    for c in comp:np.testing.assert_allclose(z[c].values,0,rtol=0,atol=2.e-6,err_msg=str(z[c].abs().nlargest(4)))
    return len(z)
def scorecard(d):
    t=d.set_index(['area','gruppo','metodo','scenario']).sort_index()
    out=[]
    for m in areas:
        for j,k in enumerate(['P1','P2','TUTTO1','TUTTO2','SOLO1','SOLO2','PARI']):
            for mode in 'FTR':
                base='COPPIA_'+('F' if mode=='F' else 'R')
                for sc in ([3] if mode=='T' else [3,0,1,2,4]):
                    a=t.xs((m,k+'_'+mode,sc),level=[0,2,3]).reindex(groups)
                    b=t.xs((m,base,sc),level=[0,2,3]).reindex(groups)
                    assert len(a)==31
                    diff=(a[met]-b[met]).values
                    assert np.isfinite(diff).all()
                    x=diff[1:,2:]
                    same=int((a.impronta==t.xs((m,'TUTTO'+k[1]+'_'+mode,sc),level=[0,2,3]).reindex(groups).impronta).sum()) if k in ['P1','P2'] else np.nan
                    out.append([m,k,mode,sc,base,*diff[0],*np.median(diff[1:],axis=0),np.all(x>1.e-9,1).sum(),np.all(x< -1.e-9,1).sum(),same])
    save(out,'peso','area variante modo scenario base CAGR maxDD Calmar Sortino med_CAGR med_maxDD med_Calmar med_Sortino migliorano peggiorano uguali_a_TUTTO')
def main():
    audit=[]
    I=cat('integrale');D=cat('DSR');B=cat('perturbazione')
    assert len(I)==93 and I.distinti.sum()==62245 and np.isfinite(I.iloc[:,2:]).all().all()
    assert len(B)==3906 and len(D)==372 and D.DSR_nom.notna().all()
    for m,g in pairs:
        with np.load(matrici/f'{m}_{g}.npz') as c:
            assert len(np.unique(c['sha256_NAV']))==int(I[(I.area==m)&(I.gruppo==g)].distinti.iloc[0])
            assert len(c['nomi'])==1028 and c['r_netto'].shape==(1028,82)
    audit.append(['Censimento',93])
    T=pd.concat([pd.read_csv(extra/f'{g}_{m}.csv') for m,g in pairs])
    assert len(T)==93*(61+8*3+8*2*4)
    save(T,'conti')
    scorecard(T)
    ref=source('cataloghi');ref=ref[ref.metodo.isin(T.metodo.unique())].copy()
    print('scenari',ref.scenario.unique(),flush=True)
    ref.scenario=ref.scenario.map({'positivo':0,'ritardo':1,'vol10':2,'cap_rit':3,'vol1':4})
    assert ref.scenario.notna().all()
    ref=ref[(ref.scenario==3)|ref.metodo.str.startswith(tuple(k+'_' for k in modes[:6]))]
    audit.append(['Conti',equiv(T,ref,key+['metodo','scenario'],met+['ordini','costi'])])
    audit.append(['Perturbazione',equiv(B,source('riesame_cataloghi'),key+['metodo','omissione'],met+['ordini','costi','cambi'])])
    d=source('probabilita').query('famiglia=="conto"')
    for crit,r in [('BP',d.query('metodo=="BP"')),('max',d[d.primo])]:
        v=D[D.criterio==crit].rename(columns={'SR_annuo':'Sharpe','DSR_dist':'DSR_distinti'})
        audit.append(['Sharpe '+crit,equiv(v,r,key+['mesi'],['N_eff','Sharpe','PSR','DSR_distinti','DSR_nom'])])
    for l in [3,6,12]:
        r=source('multipli').query('famiglia=="conto" and base=="BP" and L==@l')
        v=I.rename(columns={'RC'+str(l):'p_RC','SPA'+str(l):'p_SPA'})
        audit.append(['White e Hansen '+str(l),equiv(v,r,key,['p_RC','p_SPA'])])
        r=source('multipli_meta').query('famiglia=="conto" and base=="BP" and L==@l')
        c=v[v.gruppo!='FULL'].copy();c['entrambi']=((c.p_RC<=.05)&(c.p_SPA<=.05)).astype(int)
        a=c.groupby('area').agg(entrambi=('entrambi','sum'),med_RC=('p_RC','median'),med_SPA=('p_SPA','median')).reset_index()
        audit.append(['White e Hansen mediane '+str(l),equiv(a,r,['area'],['med_RC','med_SPA','entrambi'])])
    r=source('pbo').query('famiglia=="conto"');t=source('pbo_meta').query('famiglia=="conto"')
    f=[]
    for row in r.itertuples():
        c=row.tecnica+str(row.blocchi)+('_E' if row.criterio=='Economico' else '_SR')
        a=I[I.area==row.area].set_index('gruppo')[c]
        f.append([row.area,'conto',row.tecnica,row.blocchi,row.criterio,a.FULL,*np.quantile(a.drop('FULL'),[.5,.25,.75])])
    u=pd.DataFrame(f,columns='area famiglia tecnica blocchi criterio sotto mediana q25 q75'.split())
    audit.append(['CSCV e CPCV',equiv(u,r,list(u.columns[:5]),['sotto'])])
    audit.append(['CSCV e CPCV mediane',equiv(u,t,list(u.columns[:5]),['mediana','q25','q75'])])
    s=pd.concat([source('confronti'),source('periodi').query('periodo=="57"').assign(periodo=57)]);l=pd.read_csv(Q/'layer.csv');l['regola']=l.impostazioni.map(dict(fissa='fisso',ritarata='riesame',trasferita='trasferito'));l['periodo']=l.mesi
    s=s[s.regola.isin(l.regola.unique())&s.domanda.isin(l.domanda.unique())&s.periodo.isin([82,57])]
    audit.append(['Layer',equiv(l,s,['area','regola','domanda','periodo'],met+['med_'+c for c in met])])
    print(audit)
    save(audit,'riscontri','confronto righe')
if __name__=='__main__':main()
