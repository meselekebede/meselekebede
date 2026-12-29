from math import sin, cos, pi, exp
from pathlib import Path
from random import Random
from html import escape

OUT = Path(__file__).resolve().parents[1] / "assets"
teal, blue, white, dim = "#60f2d3", "#7aafff", "#f4f8ff", "#a6bcd5"

def text(x,y,t,size,color=white,weight=500,spacing=0,anchor="start"):
    return f'<text x="{x}" y="{y}" font-family="Arial, Helvetica, sans-serif" font-size="{size}" font-weight="{weight}" letter-spacing="{spacing}" fill="{color}" text-anchor="{anchor}">{escape(t)}</text>'

def dot(x,y,r,c,a=1):
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{c}" opacity="{a}"/>'

def line(points,c,w=1,a=1,extra=""):
    path = " ".join(f"{x:.1f},{y:.1f}" for x,y in points)
    return f'<polyline points="{path}" stroke="{c}" stroke-width="{w}" opacity="{a}" fill="none" {extra}/>'

def write(file,title,w,h,body):
    bg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img">
<title>{escape(title)}</title>
<defs>
<linearGradient id="bg" x2="1" y2=".4"><stop stop-color="#091324"/><stop offset="1" stop-color="#102949"/></linearGradient>
<linearGradient id="ink"><stop stop-color="#4588ff" stop-opacity="0"/><stop offset=".45" stop-color="#679dff"/><stop offset="1" stop-color="#54ffcf"/></linearGradient>
<clipPath id="frame"><rect width="{w}" height="{h}" rx="22"/></clipPath>
</defs>
<g clip-path="url(#frame)"><rect width="{w}" height="{h}" fill="url(#bg)"/>
"""
    (OUT/(file+".svg")).write_text(bg+"\n".join(body)+"\n</g></svg>\n",encoding="utf8")

def hero():
    rng=Random(22)
    b=['''<style>@media (prefers-reduced-motion:no-preference){.signal{animation:trace 12s linear infinite}@keyframes trace{to{stroke-dashoffset:-730}}}</style>''']
    for _ in range(108):
        b.append(dot(rng.uniform(655,1110),rng.uniform(0,320),rng.choice([.8,1,1.6]),dim,.45))
    for x in (735,860,985):
        b.append(line([(x,0),(x,320)],blue,1,.12))
    for y in (55,155,255):
        b.append(line([(650,y),(1100,y)],blue,1,.12))
    def wave(x,k):
        u=x-520
        return 268+.45*k-65*exp(-((u-200-k*2)/82)**2)-184*exp(-((u-389-k*2.45)/89)**2)+sin(u/53+k*.055)*23+k*1.65
    for k in range(44):
        pts=[(x,wave(x,k)) for x in range(500,1110,5)]
        b.append(line(pts,'url(#ink)',1.3,round(.88-.012*k,2)))
        if k in (0,13,29):
            b.append(line(pts,'url(#ink)',3,1,'class="signal" stroke-dasharray="58 672"'))
    for x,k in [(732,4),(876,0),(970,24),(1055,10)]:
        y=wave(x,k)
        b.extend([dot(x,y,13,teal,.12),dot(x,y,7,teal,.28),dot(x,y,3.6,white)])
    b.extend([line([(51,57),(86,57)],teal,4),text(102,63,'ADDIS ABABA   /   ETHIOPIA',17,teal,700,3),
              text(48,150,'Mesele Kebede Sharew',57,white,700,-2),
              text(51,204,'Applied machine learning & business development',25,dim),
              text(51,271,'NEURAL SEARCH     /     MLOPS     /     COMPUTER VISION',15,blue,700,2)])
    write('profile','Mesele Kebede Sharew · Applied machine learning and business development · Addis Ababa, Ethiopia',1100,320,b)

def cards():
    for i,(file,title,tag) in enumerate([
        ('search','Dense retrieval','MSc RESEARCH'),('risk','Delinquency risk','MLOPS LAB'),
        ('vision','Waste sorting','COMPUTER VISION'),('reviews','IMDb sentiment','NLP')]):
        b=[]
        for x in range(342,530,18):
            for y in range(10,170,18): b.append(dot(x,y,1.2,dim,.3))
        if i==0:
            for j in range(9):
                x,y=366+20*(j%3)+j*6,27+15*j
                b.extend([line([(344,89),(x,y),(490,85)],blue,1.5,.5),dot(x,y,5,teal if j%3 else blue)])
            b.extend([dot(344,89,7,white),dot(490,85,8,teal)])
        elif i==1:
            for j,h in enumerate([25,42,34,72,56,92,74,110]):
                b.append(f'<rect x="{337+j*21}" y="{140-h}" width="13" height="{h}" rx="4" fill="{blue}" opacity=".45"/>')
            pts=[(343+j*21,130-h) for j,h in enumerate([33,38,60,54,79,85,101,97])]
            b.append(line(pts,teal,3))
            for x,y in pts:b.append(dot(x,y,4,white))
        elif i==2:
            for x,y,a,d in [(349,21,1,1),(485,21,-1,1),(349,149,1,-1),(485,149,-1,-1)]:
                b.append(line([(x+a*22,y),(x,y),(x,y+d*22)],teal,4))
            for j in range(3):
                y=40+j*16
                b.append(line([(417,y),(468,y+26),(417,y+52),(366,y+26),(417,y)],(teal,blue,white)[j],3))
        else:
            for j in range(21):
                h=8+abs(sin(j*.73)*sin(j*.156))*89
                x=337+j*8
                b.append(line([(x,85-h/2),(x,85+h/2)],teal if j<11 else blue,4))
        b.extend([text(27,52,f'0{i+1}   /   {tag}',16,teal,700,1.7),text(26,112,title,36,white,700,-1)])
        write(file,title+' · '+tag,520,170,b)

if __name__=='__main__':
    hero()
    cards()
