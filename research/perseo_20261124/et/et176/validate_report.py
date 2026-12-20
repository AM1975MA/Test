"""Controllo strutturale e riconciliazione diretta del rapporto HTML."""
from lxml import html
import numpy as np
from infer import read,D,M
t=html.parse(str(D/'Perseo_ET176.html'))
assert len(t.findall('.//table'))==23 and len(t.findall('.//svg'))==3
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
keys=['UNICA','A','B','AB','F7']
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
    for v,arm,lab in zip(pane.xpath('.//polyline'),keys,pane.xpath('.//div[@class="key"]/span/b/text()')):
        assert len(v.get('points').split())==35
        x=P[(P.arm==arm)&(P.m==m)&(P.sc=='base')].cagr.item()
        assert abs(num(lab)-100*(1+x)**((__import__('datetime').date(2026,11,2)-__import__('datetime').date(2024,1,2)).days/365.2425))<.051
assert not any(k in t.getroot().text_content() for k in ['NaN','undefined'])
A=read('diagnosis_A');B=read('diagnosis_B').query('segment=="cut"')
assert (A.n_actions.sum(),A.played.sum(),A.mature.sum(),A.hits_real.sum(),A.cover_real.sum())==(51,48,46,20,19)
assert (B.n.sum(),B.positive.sum(),B.episodes.sum(),B.overlap.sum())==(98,64,80,40)
assert len(t.xpath('//section[@id="traccia"]//details//tbody/tr'))==149
assert read('gains').query("arm=='AB'").gain.max()<0
assert not read('decision').qualified.any()
print("HTML verificato. 23 tabelle, 15 selettori, 12 traiettorie e 149 decisioni.")
