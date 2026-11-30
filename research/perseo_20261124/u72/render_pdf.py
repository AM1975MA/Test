import re
from pathlib import Path
from xml.sax.saxutils import escape
from urllib.parse import urljoin
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,PageBreak,Table,TableStyle
from reportlab import rl_config

rl_config.invariant=1
root=Path(__file__).resolve().parent
for key,filename in [('DejaVu','DejaVuSans'),('DejaVuB','DejaVuSans-Bold'),('DejaVuS','DejaVuSerif')]:
    pdfmetrics.registerFont(TTFont(key,'/usr/share/fonts/truetype/dejavu/'+filename+'.ttf'))
pdfmetrics.registerFontFamily('DejaVu',normal='DejaVu',bold='DejaVuB',italic='DejaVu',boldItalic='DejaVuB')
base_url='https://github.com/AM1975MA/Test/blob/research/perseo-u72-ranking-regimi-20261130/research/perseo_20261124/u72/'
def fmt(s):
    s=escape(s)
    s=re.sub(r'\*\*(.+?)\*\*',r'<b>\1</b>',s)
    def link(m):
        path=m[2] if m[2].startswith('http') else urljoin(base_url,m[2])
        return '<a href="'+path+'" color="#17635c">'+m[1]+'</a>'
    s=re.sub(r"(?<!\*)\*([^*]+?)\*(?!\*)", r"<i>\1</i>", s)
    return re.sub(r'\[([^\]]+)\]\(([^)]+)\)',link,s)
def st(name,size,leading,font='DejaVu',c='#263647',after=0):
    return ParagraphStyle(name,fontName=font,fontSize=size,leading=leading,textColor=colors.HexColor(c),spaceAfter=after,splitLongWords=0)
body=st('Body',9.6,14.2,after=6)
title=st('Title',23,27,'DejaVuS','#143b46',13)
sub=st('Sub',11.4,14,'DejaVuB','#154e52',7)
th=st('TableHead',8.7,12.3,'DejaVuB','#ffffff')
td=st('TableData',9.1,13.4)
small=st('Caption',8.2,12.0,c='#345261',after=8)
flow=[]; width=A4[0]-2*18*mm
lines=(root/'RAPPORTO_PERSEO_U72.md').read_text().splitlines(); i=0; page=1
while i<len(lines):
    line=lines[i]
    if not line.strip(): i+=1;continue
    if line.startswith('|'):
        block=[]
        while i<len(lines) and lines[i].startswith('|'):
            row=[x.strip() for x in lines[i].strip('|').split('|')]
            if not all(re.fullmatch(r'[-: ]+',x) for x in row):block.append(row)
            i+=1
        widths={3:[.35,.35,.30],2:[.78,.22],4:[.55,.15,.15,.15],5:[.36,.14,.13,.21,.16]}[len(block[0])]
        if len(block[0])==4 and any('/' in x for row in block for x in row): widths=[.31,.23,.23,.23]
        data=[[Paragraph(fmt(x),th if j==0 else td) for x in row] for j,row in enumerate(block)]
        table=Table(data,colWidths=[n*width for n in widths],repeatRows=1,hAlign='LEFT')
        table.setStyle(TableStyle([('VALIGN',(0,0),(-1,-1),'MIDDLE'),('BACKGROUND',(0,0),(-1,0),colors.HexColor('#20565b')),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.HexColor('#edf4f3'),colors.white]),('LINEBELOW',(0,-1),(-1,-1),.6,colors.HexColor('#a5bdbc')),('LEFTPADDING',(0,0),(-1,-1),6),('RIGHTPADDING',(0,0),(-1,-1),6),('TOPPADDING',(0,0),(-1,-1),4.5),('BOTTOMPADDING',(0,0),(-1,-1),4.5)]))
        flow.extend([table,Spacer(1,10)]);continue
    if line.startswith('## '):
        page+=1; flow.extend([PageBreak(),Paragraph(fmt(line[3:]),title)])
    elif line.startswith('### '):flow.append(Paragraph(fmt(line[4:]),sub))
    elif line.startswith('# '):flow.append(Paragraph(fmt(line[2:]),title))
    else:flow.append(Paragraph(fmt(line),small if line.startswith(('¹','[','**30 novembre')) else body))
    i+=1
def page_frame(c,doc):
    w,h=A4;c.setFont('DejaVuB',8.2);c.setFillColor(colors.HexColor('#17635c'));c.drawString(18*mm,h-15*mm,'PERSEO   /   RICERCA ETF')
    c.setFont('DejaVu',8);c.drawRightString(w-18*mm,h-15*mm,'Review U72   ·   30 novembre 2026')
    c.setLineWidth(.7);c.setStrokeColor(colors.HexColor('#b3c7c4'));c.line(18*mm,h-18*mm,w-18*mm,h-18*mm)
    c.line(18*mm,15*mm,w-18*mm,15*mm);c.setFont('DejaVu',8);c.drawString(18*mm,10.5*mm,'USA   /   Europa   /   Trade Republic')
    c.drawRightString(w-18*mm,10.5*mm,str(doc.page))
dest=root/'RAPPORTO_PERSEO_U72.pdf'
doc=SimpleDocTemplate(str(dest),pagesize=A4,title='Perseo U72 · Riaddestramento e scelta dei migliori ETF',author='Progetto ETF',leftMargin=18*mm,rightMargin=18*mm,topMargin=22*mm,bottomMargin=20*mm)
doc.build(flow,onFirstPage=page_frame,onLaterPages=page_frame)
