"""Controllo strutturale e riconciliazione diretta del rapporto HTML."""
from lxml import html
import numpy as np
from infer import read,D,M
t=html.parse(str(D/'Perseo_ET178.html'))
assert len(t.findall('.//table'))==20 and len(t.findall('.//svg'))==3
ids=t.xpath('//@id')
assert len(ids)==len(set(ids))
for link in t.xpath('//a/@href'):
    assert (link.startswith('#') and link[1:] in ids) or link.startswith('https://github.com/AM1975MA/Test/') or link.startswith('https://public.econ.duke.edu/')
s=''.join(t.xpath('//style/text()'))
for i in t.xpath('//input/@id'):
    el=t.xpath('//input[@id="'+i+'"]')[0]
    assert el.getnext().get('for')==i and '#'+i+':checked ~ .'+i+'{display:block}' in s
    assert len(el.xpath('following-sibling::div[@class="pane '+i+'"]'))==1
def num(t):return float(t.replace('%','').replace('−','-').replace(',','.'))
def eq(a,b):assert abs(num(a)-100*b)<=.00501,(a,b)
P=read('gains')
keys=['UNICA','V','N','S','H','X','C','T','J','F7']
for k,field in enumerate(['cagr','gain','maxdd','exposure','orders','gain','gain','gain','gain']):
    pane='metric'+str(k) if k<5 else 'cost'+str(k-5)
    sc='base' if k<5 else ['base','cost','lag','joint'][k-5]
    rows=t.xpath('//div[@class="pane '+pane+'"]//tbody/tr')
    assert len(rows)==len(keys)
    for arm,tr in zip(keys,rows):
        cells=tr.xpath('./td')
        assert len(cells)==4
        for m,cell in zip(M,cells[1:]):
            value=P[(P.m==m)&(P.sc==sc)&(P.arm==arm)][field].item()
            if field=='orders':assert num(cell.text_content())==value
            else:eq(cell.text_content(),value)
for j,m in enumerate(M):
    pane=t.xpath('//div[@class="pane path'+str(j)+'"]')[0]
    assert len(pane.xpath('.//polyline'))==4
    for v,arm,lab in zip(pane.xpath('.//polyline'),['UNICA','V','N','C'],pane.xpath('.//div[@class="key"]/span/b/text()')):
        assert len(v.get('points').split())==35
        x=P[(P.arm==arm)&(P.m==m)&(P.sc=='base')].cagr.item()
        assert abs(num(lab)-100*(1+x)**((__import__('datetime').date(2026,11,2)-__import__('datetime').date(2024,1,2)).days/365.2425))<.051
assert not any(k in t.getroot().text_content() for k in ['NaN','undefined'])
from base178 import rd
Z=rd(D/'outcomes.csv.gz')
v=Z[Z.valid];w=Z[Z.V.ne(0)];a=w[w.valid]
assert len(z:=t.xpath('//section[@id="registro"]//details//tbody/tr'))==len(w)==81 and len(a)==79 and len(v)==450
assert (a.gain_V>1.e-10).sum()==28 and (a.gain_V< -1.e-10).sum()==50
assert list(a.groupby('V').size())==[26,28,25] and abs(a.gain_V.mean()+.003194)<1.e-6
assert (v.v3>1.e-10).sum()==177 and not ((v.v3>=v.max_gain-1.e-12)&(v.v3>1.e-12)).any()
assert len(Z[Z.y==3])==12 and (Z[Z.y==3].signal_V==4).sum()==2 and (Z[Z.y==3].v3>1.e-10).sum()==11
assert (Z.B==1).sum()==98 and (v.B==1).sum()==95 and (v.scored==True).sum()==94
assert len(read('omissions'))==206 and len(read('accounts'))==120 and read('accounts').orders.sum()==26300
assert not read('decision').qualified.any() and not read('local_decision').passed.any()
assert len(P.query("arm in ['V','N','S','H','X','C','T'] & sc=='base' & gain<0"))==21
assert (read('parity177')[['cash','weight','orders']].to_numpy()==0).all()
assert len(t.xpath('//input/@id'))==12
print('HTML validato, 20 tabelle, 12 selettori, 12 traiettorie e 81 decisioni.')
