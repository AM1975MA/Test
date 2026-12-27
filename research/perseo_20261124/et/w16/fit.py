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
