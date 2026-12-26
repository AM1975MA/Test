"""Eseguire dopo replica D2. Applica gli stessi script di calcolo al pannello senza innesti."""
from pathlib import Path
import subprocess,sys
D=Path('rebuild/senza');D.mkdir(exist_ok=True)
def run(name,s):
 p=D/(name+'.py');p.write_text(s)
 subprocess.run([sys.executable,str(p)],check=True)
def src(name):return Path('W09/'+name+'.py').read_text()
s=src('brake').replace("'D2'","'storico'").replace('D2_parametri','storico_parametri').replace("W09/stop_fit","W09/storico_fit").replace('rebuild/param','rebuild/senza/param')
run('fit',s)
s=src('grids').replace("R/'param.csv'","R/'senza/param.csv'").replace("[(False,'d2'),(True,'risk')]","[(True,'risk')]").replace("R/('grid_'+m+tag+'.npz')","R/'senza'/('grid_'+m+'d2.npz')")
s=s.replace('    if not raw:',"""    hist=np.load('et12/dati/storico/'+m+'.npz')
    ix=pd.Index(q['tickers']).get_indexer(hist['tickers']);assert ix.min()>=0
    for field in ('O','L','C','PC','observed','low_observed','close'):
        x=hist[field];y=q[field][:,ix[:x.shape[1]]]
        np.testing.assert_allclose(x,y,atol=1.e-10,rtol=0,equal_nan=True)
    if not raw:""")
run('grids',s)
s=src('dense').replace('fc=sel.load_fc()',"""fc=sel.load_fc()
orig=sel.carica
sel.carica=lambda m:orig(m,base=True)""").replace("R/f'plans_", "R/'senza'/f'plans_").replace("new=np.load(R/fn)","new=np.load(R/'senza'/fn)").replace(' assert not count','').replace('    np.testing.assert_allclose(x,y,atol=1.e-10,rtol=0,equal_nan=True)','    changes=(~np.isclose(x,y,atol=1.e-10,rtol=0,equal_nan=True))').replace("    np.testing.assert_array_equal(new['mode'][0],old['mode'][0])","    nmode=(new['mode'][0]!=old['mode'][0]).sum()").replace("len(new['mode'][0])","nmode,changes[:,:2].any(1).sum(),changes[:,2:8].any(1).sum()").replace('piani giorni','piani stati_diversi coppie_diverse attributi_diversi').replace("'dense.csv'","'storico_piani.csv'")
run('dense',s)
s=src('account').replace("Path('rebuild')","Path('rebuild/senza')").replace("readq(m,'risk')","readq(m,'d2')").replace("R/'corrected'","R.parent/'corrected'").replace("np.testing.assert_allclose(pred,np.load('../W07/archivio_S11.npy'),atol=1.e-10,rtol=0,equal_nan=True)","print('delta S11',np.nanmax(abs(pred[:,12:]-np.load('../W07/archivio_S11.npy')[:,12:]),axis=0))")
s=s.replace("('stop10',0,10),('stop50',0,50),('prima_Q',0,0)","('stop50',0,50),('lag50',1,50)").replace("            assert np.array_equal(fills,old[x]) and np.array_equal(nav,ref[x])","            print(x,'variazione NAV',nav[-1]-ref[x][-1])")
s=s.replace("B/'s11.csv'","B/'storico_s11.csv'").replace("B/'conti.csv'","B/'storico_conti.csv'").replace("B/'check.csv'","B/'storico_check.csv'").replace("B/'nav.npz'","B/'storico_nav.npz'").replace("B/'ordini.npz'","B/'storico_ordini.npz'")
s=s.replace("with np.load(R.parent/'corrected'/(m+'.npz')) as bars:","with np.load('inputs/Perseo_F29/frozen/corrette/'+m+'.npz') as bars:")
run('account',s)
