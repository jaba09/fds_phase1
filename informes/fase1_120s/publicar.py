import ctypes as c,csv
from pathlib import Path
import os
os.chdir(Path(__file__).parent)
lib=c.CDLL('libcairo.so.2')
P,D,I,S=c.c_void_p,c.c_double,c.c_int,c.c_char_p
def fn(name,types,ret=None):
    f=getattr(lib,'cairo_'+name)
    f.argtypes=types
    f.restype=ret
    return f
pdf=fn('pdf_surface_create',[S,D,D],P)(b'Informe_Fase_1.pdf',595,842)
ctx=fn('create',[P],P)(pdf)
def call(name,*types):
    f=fn(name,[P,*types])
    return lambda *args:f(ctx,*args)
rgb=call('set_source_rgb',D,D,D)
move=call('move_to',D,D)
line=call('line_to',D,D)
stroke=call('stroke')
def color(s):rgb(*(int(s[i:i+2],16)/255 for i in (0,2,4)))
navy='17324b';teal='00796f';grey='506776'
def box(x,y,w,h,co):
    color(co);call('rectangle',D,D,D,D)(x,y,w,h);call('fill')()
def font(size,bold):
    call('select_font_face',S,I,I)(b'DejaVu Sans',0,int(bold))
    call('set_font_size',D)(size)
def txt(x,y,s,size=10,b=False,co=navy):
    color(co);font(size,b);move(x,y);call('show_text',S)(s.encode())
def wrap(s,width,size,b=False):
    font(size,b);ext=(D*6)(); measure=call('text_extents',S,P)
    rows=[];r=''
    for w in s.split():
        trial=(r+' '+w).strip()
        measure(trial.encode(),ext)
        if ext[4]>width and r: rows.append(r);r=w
        else:r=trial
    return rows+[r]
def graph(y):
    data=list(csv.reader(open('temperaturas.csv')))[1:]
    svg=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 510 200" font-family="sans-serif" font-size="9">']
    def label(x,z,s,co=grey):
        txt(x+42,y+z,s,8,False,co)
        svg.append(f'<text x="{x}" y="{z}" fill="#{co}">{s}</text>')
    def path(points,co,w):
        color(co);call('set_line_width',D)(w)
        for i,(x,z) in enumerate(points):(line if i else move)(42+x,y+z)
        stroke()
        coords=' '.join(f'{x:.2f},{z:.2f}' for x,z in points)
        svg.append(f'<polyline points="{coords}" fill="none" stroke="#{co}" stroke-width="{w}"/>')
    for v in range(20,161,20):
        z=170-(v-20)
        label(3,z+3,str(v));path([(29,z),(497,z)],'d8e2e6',.6)
    for t in range(0,121,15):label(26+3.9*t,185,str(t))
    label(440,199,'Tiempo (s)');label(3,14,'°C')
    for i,co in enumerate(['c55123','305bad',teal]):
        x=125+i*100
        path([(x,11),(x+18,11)],co,2);label(x+23,14,['20 cm','10 cm','5 cm'][i],co)
        path([(29+float(r[0])*3.9,190-float(r[i+1])) for r in data],co,1.35)
    Path('temperaturas.svg').write_text(''.join(svg)+'</svg>')
    return y+213
pages=Path('Informe.md').read_text().split('\n---\n')
for num,page in enumerate(pages,1):
    box(42,26,28,4,teal)
    txt(42,47,'DINÁMICA DE FLUIDOS   /   FASE 1',9,True,teal)
    txt(442,47,'19 DIC 2026     ·     %02d / 05'%num,8,True,grey)
    box(42,799,511,1,'cbdade')
    txt(42,817,'ISO 9705    /    Investigación en curso     ·     Sin validación experimental',8,False,grey)
    y=80
    for s in page.splitlines():
        if not s:continue
        if s.startswith('# '):
            for r in wrap(s[2:],511,19,True):
                txt(42,y,r,19,True);y+=24
        elif s.startswith('## '):
            y+=5;txt(42,y,s[3:],12,True,teal);y+=19
        elif s.startswith('!'):y=graph(y-9)
        elif s.startswith('|'):
            if s.startswith('|---'):continue
            cells=[v.strip() for v in s.strip('|').split('|')]
            if cells[0] in ('Caso','Malla','Prueba','Magnitud'):row=0;y-=9
            widths={2:[121,390],3:[233,139,139],4:[119,105,110,177],5:[86,95,108,113,109]}[len(cells)]
            if num==5: widths=[181,110,110,110]
            lines=[wrap(v,w-12,8.7,row==0) for v,w in zip(cells,widths)]
            h=10+max(map(len,lines))*11
            box(42,y,511,h,navy if not row else ('e8f3f2' if row%2 else 'f2f6f9'))
            x=48
            for w,rr in zip(widths,lines):
                for i,r in enumerate(rr):txt(x,y+13+11*i,r,8.7,row==0,'ffffff' if not row else navy)
                x+=w
            y+=h;row+=1
            if cells[0] in ('Malla de 5 cm','5 cm','Puerta, un paso','Residuo global / energía aportada') and not (len(cells)==5 and cells[0]=='10 cm' and cells[1]=='124,00'):y+=17
        else:
            b=s.startswith('**')
            size=10 if num in [4,5] else 10.6
            for r in wrap(s.replace('**',''),510,size,b):
                txt(42,y,r,size,b,navy if b else '263e4d');y+=size*1.39
            y+=9
    print(num,y)
    call('show_page')()
fn('surface_finish',[P])(pdf)
