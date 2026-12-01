"""Pack the predictor evidence and the instrument-level books for the primary test."""
import argparse
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED


def main(work,out):
    for market in ['USA','EU','TR']:
        root=work/'accounts'/'JOINT'/market
        items={f'segnale/{p.name}':p for p in (work/'full'/market).glob('*') if p.is_file()}
        for name in ['ORDINI.csv.gz','NAV.csv.gz','PIANI_15.csv','PIANI_30.csv','FIT.csv','VETO_15.csv','VETO_30.csv','GIUSTIFICAZIONI.csv.gz']:
            items['conto/'+name]=root/name
        # The other variants' NAVs support independent cost and month-attribution comparisons.
        for mode in ('SESSION','RESIDUAL','JOINT_LOCALE','FLOW','FLOW21'):
            p=work/'accounts'/mode/market/'NAV.csv.gz'
            if p.exists():items[f'confronti/{mode}_NAV.csv.gz']=p
        with ZipFile(out/f'EVIDENZE_{market}.zip','w') as z:
            for dest,p in sorted(items.items()):
                entry=ZipInfo(dest,(2026,12,1,0,0,0));entry.compress_type=ZIP_DEFLATED
                z.writestr(entry,p.read_bytes())


if __name__=='__main__':
    cli=argparse.ArgumentParser();cli.add_argument('work',type=Path);cli.add_argument('out',type=Path)
    a=cli.parse_args();main(a.work,a.out)
