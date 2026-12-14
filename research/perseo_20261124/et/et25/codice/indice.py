"""Indice, controlli fra le versioni e verifica di tutte le condizioni di interesse."""
from modelli import *
def main():
    a=pd.read_csv(RES/'strumenti21.csv.gz')
    t=pd.read_csv(RES/'velocita_etf.csv.gz')
    k=['market','ticker']
    c=a[k+['n','mesi','inizio','fine']].copy()
    old=pd.read_csv('../et24/risultati/strumenti21.csv.gz')
    pd.testing.assert_frame_equal(c,old[c.columns])
    for h in 'HBTZ':
        for metric in ['Brier','MSE','Modulo','Corretti']:
            key=h+'_'+metric
            np.testing.assert_equal(a[key].values,old[key].values)
    for code,tema in [('GL','geometria'),('GB','contro_base'),('GT','contro_ottanti'),('DL','distanze'),('VL','velocita'),('AL','accelerazione'),('KL','curvatura')]:
        for met in ['Brier','MSE']:
            c[tema+'_'+met+'_pct']=(100*(1-a[code[0]+'_'+met]/a[code[1]+'_'+met])).round(5)
    for met in ['Brier','MSE']:
        for tag in ['lo','hi']:c[met+'_'+tag]=a['GL_'+met+'_'+tag]
    c['esito']=np.select([a.n==0,a.mesi<36,a.filter(like='_candidato').any(axis=1)],
                        ['nessun esito','meno di 36 mesi','da confermare'],default='nessun vantaggio robusto')
    v=t.loc[t.seq==78,k+['n','corr_prima','corr_residuo_r']].rename(columns={'n':'n78'})
    c=c.merge(v,on=k,how='left',validate='1:1')
    c['n78']=c.n78.fillna(0).astype(int)
    assert len(c)==2083 and c.n78.sum()==43151
    salva(c,'indice21.csv')
    b=pd.read_csv(RES/'bande.csv')
    s=pd.read_csv(RES/'sintesi.csv')
    rows=[]
    for met in ['Brier','MSE']:
        for co in PAIRS[1:2]+PAIRS[3:7]:
            for m in MK:
                g=b[(b.market==m)&(b.metrica==met)&(b.contrasto==co)].iloc[0]
                z=s[(s.market==m)&(s.metrica==met)]
                l=z[(z.modo=='singolo')&(z.h=='21')]
                ch=z[z.contrasto==co]
                ratio=lambda x:100*(1-g.esteso/x)
                rows.append([m,met,co,g.gain_pct,g.lo6>0,g.prima>0,g.dopo>0,g.senza>0,
                    ch[(ch.modo=='singolo')&(ch.h=='M')].gain_pct.iloc[0],ch[ch.modo=='consecutive'].gain_pct.iloc[0],
                    ratio(l[l.contrasto=='GB'].base.iloc[0]),ratio(l[l.contrasto=='GT'].base.iloc[0]),ratio(g.H),ratio(g.Z)])
    salva(pd.DataFrame(rows,columns='market metrica contrasto guadagno_pct limite_pos att1 att2 senza_migliore M_pct consecutive_pct B_pct T_pct H_pct Z_pct'.split()),'criteri.csv')
if __name__=='__main__':main()
