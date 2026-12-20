"""Controllo strutturale e riconciliazione diretta del rapporto HTML."""
from lxml import html
import numpy as np
from infer import read,D,M
t=html.parse(str(D/'Perseo_ET174.html'))
assert len(t.findall('.//table'))==11 and len(t.findall('.//svg'))==3
ids=t.xpath('//@id')
assert len(ids)==len(set(ids))
for link in t.xpath('//a/@href'):
    assert (link.startswith('#') and link[1:] in ids) or link.startswith('https://github.com/AM1975MA/Test/')
s=''.join(t.xpath('//style/text()'))
for i in t.xpath('//input/@id'):
    el=t.xpath('//input[@id="'+i+'"]')[0]
    assert el.getnext().get('for')==i and '#'+i+':checked ~ .'+i+'{display:block}' in s
    assert len(el.xpath('following-sibling::div[@class="pane '+i+'"]'))==1
def num(t):return float(t.replace('%','').replace('−','-').replace(',','.'))
def eq(a,b):assert abs(num(a)-100*b)<=.00501,(a,b)
P=read('gains');F=read('f_gains')
for k,sc in enumerate(['base','cost','lag','joint']):
    for j,tr in enumerate(t.xpath('//div[@class="pane sc'+str(k)+'"]//tbody/tr')):
        col=[u.text_content() for u in tr];m=col[0];assert m==M[j]
        p=P[P.m.eq(m)&P.sc.eq(sc)].set_index('arm');f=F[F.m.eq(m)&F.sc.eq(sc)].set_index('arm')
        for x,y in zip(col[1:],[p.cagr.UNICA,p.cagr.H22,p.vs_u.H22,f.cagr.M2,f.vs_u.M2]):eq(x,y)
for j,m in enumerate(M):
    pane=t.xpath('//div[@class="pane mk'+str(j)+'"]')[0]
    for v,p,arm,lab in zip(pane.xpath('.//polyline'),[P,P,F],['UNICA','H22','M2'],pane.xpath('.//div[@class="key"]/span/b/text()')):
        assert len(v.get('points').split())==35
        x=p[(p.arm==arm)&(p.m==m)&(p.sc=='base')].cagr.item()
        assert abs(num(lab)-100*(1+x)**((31+28+31+30+31+30+31+31+30+31+366+365)/365.2425))<.051
assert not any(k in t.getroot().text_content() for k in ['NaN','undefined'])
print('OK · selettori, tabelle, 4 scenari, 9 traiettorie e valori finali.')
