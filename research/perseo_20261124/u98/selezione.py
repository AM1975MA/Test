"""One common development choice. The confirmation files are never opened here."""
from pathlib import Path
import argparse
import json
import pandas as pd
from traiettorie import SPEED
def select(root,dest,stage):
    tables=[]
    for m in ['EU','USA','TR']:
        d=pd.read_csv(root/m/'origini.csv.gz')
        assert d.fine.max()<'2024-01-01'
        w=d.pivot(index='origine',columns='metodo',values='errore')
        assert not w.isna().any().any()
        score=w.mean()/w.piatta.mean()
        tables.append(score.rename(m))
    s=pd.concat(tables,axis=1);s['media']=s.mean(axis=1)
    path=dest/'scelte.json'
    choice=json.loads(path.read_text()) if stage!='base' else {}
    field=stage
    eligible=s if stage=='base' else s.loc[SPEED] if stage=='velocita' else s.loc[s.index.str.startswith('curva_')]
    choice[field]=eligible.media.idxmin()
    if stage!='base':
        a=s.loc[choice[field],['EU','USA','TR']]
        b=s.loc[choice['base'],['EU','USA','TR']]
        choice[field+'_migliora_ogni_mercato_sviluppo']=bool((a<b).all())
    path.write_text(json.dumps(choice,indent=2,ensure_ascii=False)+'\n')
    s.sort_values('media').to_csv(dest/('sviluppo_'+stage+'.csv'),index_label='metodo')
    print(s.sort_values('media').round(6).to_string());print(choice)
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('stage');a.add_argument('input',type=Path);a.add_argument('out',type=Path)
    p=a.parse_args();select(p.input,p.out,p.stage)
