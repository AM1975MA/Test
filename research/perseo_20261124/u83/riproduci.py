"""Recompute all research outputs using the U81 working directory as cwd."""
import argparse
import os
from pathlib import Path
import subprocess
import sys
HERE=Path(__file__).resolve().parent
SPECS=(("U76","USA"),("U76","EU"),("U76","TR"),("U78","TR"))
MODES=("SCALA","SEDUTA","NOTTE","TOTALE","COPERTURA","OROLOGIO","ENTRAMBE","ADATTIVA","INVERSA","SEDUTA55","SEDUTA60",
       "CONSENSO","DISACCORDO","TOTALE_INV","PRIMO","SECONDO","TOTALE55","TOTALE60")
def call(script,*args):
    subprocess.run([sys.executable,str(HERE/script),*map(str,args)],check=True,
                   env={**os.environ,"OPENBLAS_NUM_THREADS":"1","OMP_NUM_THREADS":"1","PYTHONDONTWRITEBYTECODE":"1"})
if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("work",type=Path);p.add_argument("output",type=Path)
    a=p.parse_args();work=a.work.resolve();out=a.output.resolve();out.mkdir(exist_ok=True,parents=True)
    for period,modes in (("full",MODES),("prefix",("SCALA","SEDUTA","TOTALE","ADATTIVA","ENTRAMBE"))):
        for parent,market in SPECS:
            for mode in modes:
                if mode=="OROLOGIO" and market=="USA":continue
                call("replay.py",parent,market,mode,work/period,*(["--cut"] if period=="prefix" else []))
    call("analisi.py",work,Path.cwd(),out)
    call("ordini_fissi.py",work,Path.cwd(),out)
    call("storico2019.py",out/"ESTENSIONE_2019.csv")
    call("archivio.py","pack",work,out)
    call("archivio.py","verify",out)
