from pathlib import Path
src0=Path('eq13/segnali.py').read_text()
exec(src0[:src0.index('pd.DataFrame(audit,')].replace('for e in extra:', 'for e in []:').replace("T/(label+'.npz')","T/('test_'+label+'.npz')"))
