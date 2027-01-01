"""Common shock on the actual invested amounts at the last mark. A hypothetical comparison only."""
from raccolta import *
def main():
    rows=[];cost=[]
    for base in ['Z','I150']:
        for sc in ['c1','c2','s1','s2']:
            u=pd.read_parquet(D/'TR_nav_e.parquet')
            u=u[(u.base==base)&(u.scenario==sc)&(u.regola.isin(['Base','VetoF']))]
            last=u[u.data==u.data.max()].set_index('regola')
            assert len(last)==2
            orig=last.loc['Base'];vf=last.loc['VetoF']
            gap=orig.attivo-vf.attivo
            target=max(0.,orig.attivo/orig.nav*vf.nav-vf.attivo)
            # Hypothetical one-time correction to baseline proportion, two fills (+1 per fill).
            rate=(15 if sc[0]=='c' else 30)/1e4
            for shock in [0,.01,.05,.10,.20]:
                fee=(2+rate*target*(1+shock)) if target>0 else 0
                difference=vf.nav-orig.nav-shock*gap-fee
                rows.append(dict(base=base,scenario=sc,rimbalzo_pct=100*shock,divario_investito=gap,riallineamento=target,
                            costo_ipotetico=fee,delta_residuo=difference))
            daily=u.pivot(index='data',columns='regola',values='nav')
            ch=pd.DatetimeIndex(pd.read_parquet(D/'mesi.parquet').query("area=='TR'").prima)
            for month in ['2025-03','2025-04','2026-10']:
                i=ch.strftime('%Y-%m').get_loc(month);x=ch[i];y=ch[i+1] if i+1<len(ch) else daily.index[-1]
                rv=daily.loc[y]/daily.loc[x]-1
                cost.append(dict(base=base,scenario=sc,mese=month,base_pct=100*rv.Base,protetto_pct=100*rv.VetoF,delta_pp=100*(rv.VetoF-rv.Base)))
    save(rows,'rientro');save(cost,'mesi_chiave')
    print(pd.DataFrame(rows).query("base=='Z' and scenario=='c1'").round(2).to_string(index=False))
    print(pd.DataFrame(cost).query("base=='Z' and scenario=='c1'").round(3).to_string(index=False))
if __name__=='__main__':main()
