"""Write standard individually readable XZ-compressed NAV and order CSVs."""
import gzip
import lzma
from pathlib import Path
import shutil
from prepara import CACHE, HERE

def main():
    dest=HERE/"results/replay"
    dest.mkdir(parents=True,exist_ok=True)
    for p in sorted((CACHE/"results").glob("*.csv.gz")):
        target=dest/(p.stem+".xz")
        with gzip.open(p,"rb") as src,lzma.open(target,"wb",preset=5) as out:
            shutil.copyfileobj(src,out)

if __name__=="__main__":
    main()
