from pathlib import Path
import pandas as pd,numpy as np
R=Path('eq15')
d=pd.read_csv(R/'annuali.csv');m=pd.read_csv(R/'mensili.csv');m['periodo']=m.mese.str[:4]
v=m.groupby(['ramo','modello','partenza','periodo']).rendimento.apply(lambda x:(1+x).prod()-1).reset_index()
a=v.merge(d[d.conto=='P'],how='left',on=['ramo','modello','partenza','periodo'],validate='one_to_one')
assert len(a)==120 and a.rendimento_y.notna().all() and max(abs(a.rendimento_x-a.rendimento_y))<1e-12
for line in pd.read_csv(R/'audit.csv').itertuples():
 u=np.load('tmp15/%s_%s_%s.npz'%(line.ramo,line.conto,line.partenza))
 assert sum(u['sizes'])==line.eseguiti
 np.testing.assert_array_equal(u['daily'][:,u['m']-u['m'][0]],u['nav'][u['key'][:,0]==90])
import subprocess,json,re
s=Path('../Perseo_EQ15.html').read_text()
panels=re.findall(r'<div class="panel" id="(.*?)">(.*?)</details></div>',s,re.S)
assert len(panels)==6
for key,body in panels:
 assert body.count('<polyline')==4
 assert body.split('<details>')[1].count('<tr>')==(35 if key.endswith('48') else 83)
 print(key,body.split('<td>CAGR</td>')[1].split('</tr>')[0])
js="""const assert=require('node:assert')
const panels="""+json.dumps([{'id':i[0]} for i in panels])+"""
const selectors={'#model':{value:'X'},'#start':{value:'0'}}
const document={querySelector:s=>selectors[s],querySelectorAll:s=>panels};
"""+s.split('<script>')[1].split('</script>')[0]+"""
for (let key of ['UNICA','X','UO'])for(let t of ['0','48']){
model.value=key;model.onchange();start.value=t;start.onchange()
assert.deepEqual(panels.filter(p=>!p.hidden).map(p=>p.id),[key+t])
}"""
subprocess.run(['node','-e',js],check=True)
