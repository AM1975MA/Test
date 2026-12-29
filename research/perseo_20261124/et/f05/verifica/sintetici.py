"""Esempi artificiali di controllo, senza barre finanziarie né dati di produzione.
Usare python3 sintetici.py /percorso/f05/motore.py. Richiede NumPy.
"""
from pathlib import Path
import importlib.util
import sys
import numpy as np

assert __debug__
spec = importlib.util.spec_from_file_location('sim_F05',Path(sys.argv[1]))
M = importlib.util.module_from_spec(spec)
spec.loader.exec_module(M)

def run(variant, *, lag=0, stop=False, price=100., changes=None, vol=None,
        open0=None, low0=None, confirm=100., close0=None, range0=None, lin=1., last=None, caps=None, duo=False):
    n = 12
    grid = dict(O=np.zeros((n,5)), cooldown_rule=np.zeros(n), recovery=np.zeros(n))
    shape = n,3
    op = np.full(shape, price)
    pc = op.copy()
    lo = op.copy()
    seen = np.ones(shape,dtype=bool)
    conf = np.full((n-2,3),confirm)
    med = np.full(shape,100000.)
    volume = med.copy()
    for k,j,u in (caps or []):volume[k,j]=u
    if stop:lo[4,0]=.94*price
    if open0 is not None:op[0,0]=open0
    if low0 is not None:lo[0,0]=low0
    if vol is not None:volume[0,0]=vol
    if close0 is not None:pc[0,0]=close0
    if range0 is not None:med[0,0]=range0
    if last is not None:
        op[-1]=last
        lo[-1]=last
    ids=np.tile(np.array([[0,1]]),(n,1))
    if duo:ids[1:]=[1,2]
    w=np.zeros((n,2))
    w[:,0]=lin
    for date,weights in (changes or {}).items():w[date:]=weights
    sim=M.prepara(grid,(op,lo,pc,seen,conf,med,None),volume)
    y,a,b=sim('TR',ids,w,np.ones(n),np.full(shape,.055),np.ones(n),0,n-1,
              lag=lag,bp=15,slip=10,intere=1,volume=.1,shock=False,metodo=variant)
    return a, y

def orders(variant, **kwargs):
    a=run(variant, **kwargs)[0]
    return list(zip(map(int,a['day']),map(int,a['id']),map(int,a['qty'])))

# Rispetto del limite inclusivo e uso della sola vigilia per la quantità.
assert orders('B',open0=102.)==[(0,0,95)]
assert orders('B',open0=102.01)==[]
assert orders('B',open0=98.)==[(0,0,95)]
# Cambio totale di ETF. La vendita odierna non aumenta la cassa già prenotata.
rot={1:(0.,1.)}
assert orders('B',changes=rot)==[(0,0,95),(1,0,-95),(2,1,94)]
assert orders('P',changes=rot)==[(0,0,95),(1,0,-95),(1,1,4),(2,1,90)]
# Due acquisti simultanei in parti uguali. Si dividono i resti finanziabili
# prima della vendita anche se la liquidità finale sarà più alta.
two={1:(.5,.5)}
assert orders('P',changes=two,duo=True)==[(0,0,95),(1,0,-95),(1,1,2),(1,2,2),(2,1,45),(2,2,45)]
# Mancato acquisto, riprova e annullamento quando la richiesta cambia.
assert orders('R',open0=103.)==[(1,0,95)]
assert orders('R',open0=103.,changes=rot)==[(1,1,95)]
assert orders('B',vol=30.)==[(0,0,3)]
assert orders('R',vol=30.)==[(0,0,3),(1,0,91)]
assert orders('R',range0=0.)==[(1,0,95)]
# Esclusione dei soli piccoli aggiustamenti, mai delle uscite totali.
small={1:(.999,0.),2:(0.,0.)}
assert orders('M',price=20.,changes=small)==[(0,0,475),(2,0,-475)]
assert orders('B',price=20.,changes=small)==[(0,0,475),(1,0,-2),(2,0,-473)]
# Stop al quarto indice. La conferma disponibile due sedute dopo, con
# ritardo due, può riferirsi al giorno antecedente lo stop. G la ignora.
for p in ('B','G','S','M','C'):
    a=run(p,lag=2,stop=True)[0]
    b=a[a['qty']>0]
    assert b['day'][1]==(8 if p=='G' else 6)
    exit_ = a[a['qty']<0][0]
    if p=='S':
        assert exit_['day']==5 and abs(exit_['price']-99.9)<1.e-9
    else:
        assert exit_['day']==4 and abs(exit_['price']-94.5*.999)<1.e-9
# Acquisto e stop dello stesso giorno usano insieme la capienza del titolo.
for method in ('B','P','R','M','C'):
    a = run(method, low0=90., vol=1000.)[0]
    assert list(a['qty'][:3])==[95.,-5.,-90.]
    assert list(a['day'][:3])==[0,0,1] and list(a['stop'][:3])==[0,1,0]
# Riduzione ordinaria parzialmente eseguita, poi revocata al cambio del piano.
# L'ordine residuo di vendita non deve essere ripresentato al nuovo obiettivo.
assert orders('B',changes={1:(0.,0.),2:(1.,0.)},caps=[(1,0,100.)])==[(0,0,95),(1,0,-10),(2,0,9)]
# La vendita urgente per stop ha precedenza su una richiesta di riacquisto,
# anche quando la scadenza ordinaria di rientro è già trascorsa.
constrained=[(4,0,100.)]+[(k,0,0.) for k in range(5,9)]
for p in ('B','P','R','M','C','G','S'):
    a=run(p,stop=True,caps=constrained)[0]
    assert not np.any((a['day']>=5)&(a['day']<9))
    urgent=a[a['day']==9]
    assert len(urgent)==1 and urgent[0]['qty']==(-95 if p=='S' else -85)
    assert abs(urgent[0]['price']-99.9)<1.e-9
    assert a[a['qty']>0]['day'][1]==10
# Alterare l'ultima apertura di sola valutazione non altera gli ordini.
for p in ('B','C','P','R','M','G','S','V'):
    first, y = run(p,changes=rot)
    other, z = run(p,changes=rot,last=1.e4)
    np.testing.assert_array_equal(first,other)
    np.testing.assert_array_equal(y[:-1],z[:-1])
print('Verifiche sintetiche superate.')
