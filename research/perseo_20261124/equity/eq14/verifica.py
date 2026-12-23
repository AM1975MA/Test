"""Verifica di tutte le tabelle e delle serie SVG tramite Node e precompilazione del caso base."""
from pathlib import Path
import subprocess,json
p=Path('../Perseo_EQ14.html');page=p.read_text()
src=page.split('<script>')[1].split('</script>')[0]
before="""const elements={market:{value:'P'},stress:{value:'base'}},document={getElementById:id=>elements[id]??={}};"""
after="""
const def=JSON.stringify(elements)
for(let m of ['P','USA','EU','TR','IT','VOL','M']) for(let t of ['base','congiunto','costo','ritardo']){
$('market').value=m;$('stress').value=t;render()
if($('grid').innerHTML.split('<tr').length-1!=(m==='M'?12:16))throw Error('righe')
if(/NaN|undefined/.test($('grid').innerHTML+$('chart').innerHTML))throw Error('numeri')
if(!$('plot').hidden&&$('chart').innerHTML.split('<polyline').length!==5)throw Error('plot')
}
console.log(def)"""
z=json.loads(subprocess.run(['node'],input=before+src+after,text=True,check=True,capture_output=True).stdout)
for k in ['note','grid','key','chart']:
 a=page.index('>',page.index('id="'+k+'"'))+1
 end=page.index({'note':'</p>','key':'</div>','chart':'</svg>','grid':'</tbody>'}[k],a)
 page=page[:a]+(z[k]['textContent'] if k=='note' else z[k]['innerHTML'])+page[end:]
assert '22,05%' in z['grid']['innerHTML']
p.write_text(page)
print('28 viste verificate')
