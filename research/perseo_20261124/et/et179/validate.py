"""Audit automatico delle tabelle, delle serie e dei collegamenti del rapporto."""
from lxml import html
from shared import *
t=html.parse(str(D/'Perseo_ET179.html'))
assert len(t.findall('.//table'))==13 and len(t.findall('.//svg'))==3
ids=t.xpath('//@id');assert len(ids)==len(set(ids))
for link in t.xpath('//a/@href'):
    assert (link.startswith('#') and link[1:] in ids) or link.startswith('https://github.com/AM1975MA/Test/')
s=''.join(t.xpath('//style/text()'))
for i in t.xpath('//input/@id'):
    elem=t.xpath('//input[@id="'+i+'"]')[0]
    assert elem.getnext().get('for')==i and '#'+i+':checked ~ .'+i+'{display:block}' in s
    assert len(elem.xpath('following-sibling::div[@class="pane '+i+'"]'))==1
def num(c):return float(c.text_content().replace('%','').replace('−','-').replace(',','.'))
def pane(i):return t.xpath('//div[@class="pane '+i+'"]')[0]
P=read('gains')
for j,sc in enumerate(['base','cost','lag','joint']):
    rows=pane('sc'+str(j)).xpath('.//tbody/tr')
    assert len(rows)==3
    for m,tr in zip(M,rows):
        p=P[(P.sc==sc)&(P.m==m)].set_index('arm').cagr
        actual=[num(x) for x in tr.xpath('./td')[1:]]
        assert np.allclose(actual,100*np.array([p.UNICA,p.H11,p.H21,p.H21-p.H11,p.H21-p.UNICA]),atol=.005001,rtol=0.)
for j,ref in enumerate(['ET130','ET90']):
    z=read('predictive').query('ref==@ref').set_index(['group','m'])
    for k,tr in zip(['all','other','F7','fav','mate'],pane('pred'+str(j)).xpath('.//tbody/tr')):
        assert np.allclose([num(x) for x in tr.xpath('./td')[1:]],[100*z.loc[k,m].rel for m in M],atol=.005001,rtol=0)
for j,m in enumerate(M):
    z=pane('area'+str(j))
    assert len(z.xpath('.//polyline'))==3 and len(z.xpath('.//tbody/tr'))==10
    for line,k,b in zip(z.xpath('.//polyline'),['UNICA','H11','H21'],z.xpath('.//div[@class="key"]/span/b')):
        assert len(line.get('points').split())==35
        row=read('accounts').query('m==@m and arm==@k and sc=="base"').iloc[0]
        assert abs(num(b)-100*row.final/row.initial)<.051
assert len(t.xpath('//section[@id="azioni"]//tbody/tr'))==5
assert read('changes').common.sum()==38 and read('ordering').added_ties.sum()==10307
assert read('accounts').orders.sum()==24950 and len(read('parity174'))==84
assert len(read('technical'))==28 and read('technical').verified.all()
assert not read('verdict').both.any() and 'NaN' not in t.getroot().text_content()
print('Rapporto verificato, 13 tabelle, 9 selettori, 9 traiettorie e 5 divergenze.')
