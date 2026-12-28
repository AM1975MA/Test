"""Ristima in directory separata dello stop di W23 su tutti gli universi con taglio fisico periodico."""
from pathlib import Path
src=Path('W23/stima.py').read_text()
assert "out=root/'W23/privato'" in src and "['I','A']" in src
src=src.replace("out=root/'W23/privato'","out=root/'W30/privato'").replace("['I','A']","['I']")
src=src.replace('if mon.month==1 or mon==mo[-1]:','if True:')
exec(compile(src,'W23/stima.py','exec'))
if __name__=='__main__':
    old=root/'W23/privato'
    ref=pd.read_csv(old/'fit.csv').query("fonte=='I'").reset_index(drop=True)
    pd.testing.assert_frame_equal(pd.read_csv(out/'fit.csv'),ref)
    for g in groups:
        f=Path('distanze')/f'{g}_I.npz'
        assert (old/f).read_bytes()==(out/f).read_bytes()
    print('Stime mensili con eventi fisicamente troncati e distanze identiche',len(ref))
