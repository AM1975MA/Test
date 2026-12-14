"""Impagina il testo HTML in sei pagine A4 senza dipendenze di rete."""
from pathlib import Path
from lxml import html
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import simpleSplit
W,H=A4;L=41;R=W-L;B=R-L
name='Perseo_ET21_Fase_e_residuo'
for font,s,alt in [('I','400Regular',''),('B','700Bold','-Bold')]:
    path=Path('/usr/share/fonts/truetype/artifacts/inter/Inter_'+s+'.ttf')
    if not path.exists():path=Path('/usr/share/fonts/truetype/dejavu/DejaVuSans'+alt+'.ttf')
    fm.registerFont(TTFont(font,str(path)))
C=Canvas(name+'.pdf',pagesize=A4,invariant=1)
C.setTitle('Perseo ET21 | Fase e residuo');C.setAuthor('Perseo · ricerca ETF')
ink='#143446';mut='#415E6E';teal='#006E63';line='#C7D6D8'
def text(s,x,y,size=10,f='I',color=ink,align='l'):
    if not show:return
    C.setFont(f,size);C.setFillColor(HexColor(color))
    {'l':C.drawString,'r':C.drawRightString}[align](x,H-y,str(s))
def box(x,y,w,h,c):
    if not show:return
    C.setFillColor(HexColor(c));C.rect(x,H-y-h,w,h,stroke=0,fill=1)
def render(page,fac):
    y=41
    for node in page:
        tag=node.tag;cl=node.get('class');s=node.text_content()
        if tag in ['header','footer']:
            if tag=='footer':
                end=y;y=811;box(L,y-14,B,.7,line)
            text(node[0].text_content(),L,y,8.5,'B' if tag=='header' else 'I',teal if tag=='header' else mut)
            text(node[1].text_content(),R,y,8.5,'B',mut,'r')
            if tag=='header':y+=10;box(L,y,B,1.3,ink);y+=10
        elif tag in ['h1','h2','p','aside']:
            size={'h1':23.4,'h2':13.0,'p':10.4,'aside':10.1}[tag]
            if cl=='lead':size=12.4
            if cl=='small':size=8.85
            size*=fac
            h=size*(1.17 if tag in ['h1','h2'] else 1.41)
            y+=fac*({'h1':5,'h2':8,'p':2,'aside':6}[tag])
            f='B' if tag[0]=='h' else 'I'
            margin=12 if tag=='aside' else 0
            lines=simpleSplit(s,f,size,B-2*margin-1)
            if tag=='aside':
                box(L,y,B,h*len(lines)+18,'#E7F4F0');box(L,y,2.7,h*len(lines)+18,teal);y+=8
            for z in lines:
                text(z,L+margin,y+size,size,f,mut if cl in ['small','lead'] else (teal if tag=='aside' else ink));y+=h
            y+=fac*(13 if tag=='aside' else 6)
        elif cl=='figures':
            y+=5;ww=(B-16)/3
            for j,n in enumerate(node):
                x=L+j*(ww+8);box(x,y,ww,53*fac,'#EEF4F4')
                text(n[0].text_content(),x+10,y+25*fac,20*fac,'B',teal);text(n[0].tail,x+10,y+42*fac,9*fac,'I',mut)
            y+=60*fac
        elif cl=='scroll':
            rows=[[z.text_content() for z in r] for r in node.xpath('.//tr')]
            for sz in [9.5,9.25,9.,8.75,8.5,8.25,8.,7.75,7.5]:
                sizes=[max(fm.stringWidth(row[j],('B' if j==0 or i==0 else 'I'),(sz-.55 if i==0 else sz)*fac) for i,row in enumerate(rows))+12 for j in range(len(rows[0]))]
                if sum(sizes)<=B:break
            assert sum(sizes)<=B
            widths=[s+(B-sum(sizes))/len(sizes) for s in sizes];dy=22.5*fac
            for i,row in enumerate(rows):
                x=L;box(x,y,B,dy,ink if i==0 else ('#F1F5F6' if i%2==0 else '#FFFFFF'))
                for j,cell in enumerate(row):
                    text(cell,x+6 if j==0 else x+widths[j]-6,y+dy*.66,(sz-.55 if i==0 else sz)*fac,('B' if j==0 or i==0 else 'I'),('#FFFFFF' if i==0 else ink),('r' if j else 'l'));x+=widths[j]
                y+=dy;box(L,y,B,.45,line)
            y+=5
        elif cl=='legend':
            for j,lab in enumerate(['D originale','D filtrato']):
                x=L+92*j;box(x,y+3,9,7,'#718598' if j==0 else teal);text(lab,x+14,y+10,9,'I',mut)
            y+=15
        elif tag=='svg':
            k=B/640;yy=fac*.76
            for elm in node.iterdescendants():
                if elm.tag not in ['rect','text']:continue
                xx=L+k*float(elm.get('x'));y1=y+yy*float(elm.get('y'))
                if elm.tag=='rect':box(xx,y1,k*float(elm.get('width')),yy*12,elm.get('fill'))
                else:text(elm.text_content(),xx,y1,9.3*fac,'B' if elm.get('font-weight') else 'I')
            y+=yy*160
    return end
doc=html.fromstring(Path(name+'.html').read_text())
for page in doc.xpath('//section'):
    show=False
    for ix in range(105,79,-1):
        fac=ix/100
        if render(page,fac)<781:break
    show=True;y=render(page,fac);print(page.get('id'),fac,round(y));assert y<782;C.showPage()
C.save()
