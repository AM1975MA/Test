"""Controllo strutturale e riconciliazione diretta del rapporto HTML."""
from lxml import html
import numpy as np
from infer import read,D,M
t=html.parse(str(D/'Perseo_ET177.html'))
assert len(t.findall('.//table'))==22 and len(t.findall('.//svg'))==3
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
keys=['UNICA','B','H','S','P','J','D','R','F7']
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
    for v,arm,lab in zip(pane.xpath('.//polyline'),['UNICA','H','D','J'],pane.xpath('.//div[@class="key"]/span/b/text()')):
        assert len(v.get('points').split())==35
        x=P[(P.arm==arm)&(P.m==m)&(P.sc=='base')].cagr.item()
        assert abs(num(lab)-100*(1+x)**((__import__('datetime').date(2026,11,2)-__import__('datetime').date(2024,1,2)).days/365.2425))<.051
assert not any(k in t.getroot().text_content() for k in ['NaN','undefined'])
b=read('byclass').groupby('group').sum(numeric_only=True)
assert tuple(b.loc[['both','single','none'],'n'])==(12,25,58)
assert tuple(b.loc[['both','single','none'],'help'])==(11,15,7)
a=read('recoveries').query("sample=='actual'").sum(numeric_only=True)
assert (a.n,a.short_positive,a.held,a.lost,a.late,a.end_positive,a.help,a.help_at_open)==(96,64,52,12,10,62,34,33)
assert read('capture').query("group=='both'").signal.sum()==0
assert len(t.xpath('//section[@id="registro"]//details//tbody/tr'))==98
assert len(read('focus'))==5 and len(read('omissions'))==149 and len(read('accounts'))==108
assert read('accounts').orders.sum()==23946 and not read('decision').qualified.any()
assert np.array_equal(P[P.arm=='J'].cagr,P[P.arm=='S'].cagr)
assert read('coverage').scored.sum()==454
assert all(read('split').query("group=='all'").total_pct>0)
print("HTML verificato. 22 tabelle, 15 selettori, 12 traiettorie e 98 diramazioni.")
