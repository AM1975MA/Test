"""Static verification of the offline report including all tables and series."""
from lxml import html
from shared import *
doc=html.fromstring((H/'Perseo_ET64-66.html').read_text())
assert len(doc.xpath('//table'))==17 and not doc.xpath('//script|//*[@src]')
assert len(doc.xpath('//input[@checked]'))==1
for m in M:
    s,=doc.xpath(f'//section[@class="{m}"]')
    assert len(doc.xpath(f'//input[@id="{m}"]/following-sibling::label[@for="{m}"]'))==1
    assert '#'+m+':checked~.'+m in doc.xpath('//style')[0].text
    assert len(s.xpath('.//details'))==3
    assert len(s.xpath('.//polyline')[0].get('points').split())==59
    r=s.xpath('.//details[last()]//tbody/tr')
    d=get('directions').merge(get('labels')).merge(get('application')).query('market==@m').sort_values('mi')
    assert len(r)==len(d)==58
    for v,z in zip(r,d.itertuples()):
        cells=v.xpath('td/text()')
        assert cells[0]==z.month+('*' if z.reset else '')
        assert cells[2]==f'{round(100*z.weight_A)}%'
        assert abs(float(cells[3].replace('−','-').replace(',','.'))-z.gap)<.0050001
    print(m,len(r),'decisions, 59 index points, 3 details')
