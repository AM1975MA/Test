"""Controllo strutturale e riconciliazione diretta del rapporto HTML."""
from lxml import html
import numpy as np
from infer import read,D,M
t=html.parse(str(D/'Perseo_ET175.html'))
assert len(t.findall('.//table'))==13 and len(t.findall('.//svg'))==3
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
for k,sc in enumerate(['base','cost','lag','joint']):
    for j,tr in enumerate(t.xpath('//div[@class="pane sc'+str(k)+'"]//tbody/tr')):
        col=[u.text_content() for u in tr];m=col[0];assert m==M[j]
        p=P[P.m.eq(m)&P.sc.eq(sc)].set_index('arm')
        for x,y in zip(col[1:],[p.cagr.UNICA,p.cagr.S,p.vs_u.S,p.dd.UNICA,p.dd.S]):eq(x,y)
for j,m in enumerate(M):
    pane=t.xpath('//div[@class="pane mk'+str(j)+'"]')[0]
    for v,p,arm,lab in zip(pane.xpath('.//polyline'),[P,P,P],['UNICA','S','H22'],pane.xpath('.//div[@class="key"]/span/b/text()')):
        assert len(v.get('points').split())==35
        x=p[(p.arm==arm)&(p.m==m)&(p.sc=='base')].cagr.item()
        assert abs(num(lab)-100*(1+x)**((31+28+31+30+31+30+31+31+30+31+366+365)/365.2425))<.051
assert not any(k in t.getroot().text_content() for k in ['NaN','undefined'])
print('OK · selettori, tabelle, 4 scenari, 9 traiettorie e valori finali.')
A=read('pairs');Q=read('coverage');S=read('local').query('group=="main"')
assert Q.observed.sum()==6591 and S.n.sum()==6591 and S.n.sum()-S.n_clear.sum()==1798
assert Q.n_f7.sum()==33 and Q.eligible.sum()==6755
assert read('match_summary').scored.sum()==4042
assert A.flag.sum()==14 and A[A.flag==1].hit.sum()==9
assert len(A[(A.flag==1)&(A.label==1)])==7
assert len(A[(A.flag==1)&(A.label==1)&(A.hit==1)])==3
print('OK · coperture, avvisi e inversioni')
