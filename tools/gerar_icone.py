import re, sys
from PIL import Image, ImageDraw, ImageFont
svg=open('/Applications/AnycubicSlicerNext.app/Contents/Resources/images/Anycubic_logo_max.svg').read()
polys=[]
for m in re.finditer(r'<path[^>]*\sd="([^"]+)"[^>]*fill="([^"]+)"',svg):
    d,fill=m.groups()
    if re.search(r'[CcSsQqAaTt]',d): continue
    toks=re.findall(r'[MLHVZmlhvz]|-?\d*\.?\d+(?:e-?\d+)?',d)
    pts=[];x=y=0;i=0;cmd=None
    while i<len(toks):
        t=toks[i]
        if t.isalpha(): cmd=t;i+=1; 
        if cmd in 'Zz': continue
        if cmd in 'ML': x=float(toks[i]);y=float(toks[i+1]);i+=2
        elif cmd=='H': x=float(toks[i]);i+=1
        elif cmd=='V': y=float(toks[i]);i+=1
        else: raise SystemExit('cmd '+cmd)
        pts.append((x,y))
    if max(p[0] for p in pts)<70: polys.append((pts,fill))
xs=[p[0] for pts,_ in polys for p in pts]; ys=[p[1] for pts,_ in polys for p in pts]
print(len(polys),min(xs),max(xs),min(ys),max(ys), set(f for _,f in polys))
N=1024
img=Image.new('RGBA',(N,N),(0,0,0,0)); d=ImageDraw.Draw(img)
d.rounded_rectangle([0,0,N-1,N-1],radius=200,fill=(0,0,0,255))
# marca no topo
bw=max(xs)-min(xs); bh=max(ys)-min(ys); H=400; sc=H/bh; ox=(N-bw*sc)/2-min(xs)*sc; oy=110-min(ys)*sc
for pts,fill in polys:
    d.polygon([(ox+x*sc,oy+y*sc) for x,y in pts],fill=fill)
# linha de baixo: arquivo 3MF -> KX
F='/System/Library/Fonts/Supplemental/Arial Bold.ttf'
big=ImageFont.truetype(F,250); small=ImageFont.truetype(F,82)
y0=610; fx=90; fw=230; fh=290; c=70; W=(255,255,255,255)
d.polygon([(fx,y0),(fx+fw-c,y0),(fx+fw,y0+c),(fx+fw,y0+fh),(fx,y0+fh)],fill=W)
d.polygon([(fx+fw-c,y0),(fx+fw,y0+c),(fx+fw-c,y0+c)],fill=(150,150,150,255))
d.text((fx+fw/2,y0+fh-70),'3MF',font=small,fill=(0,0,0,255),anchor='mm')
ay=y0+fh/2; d.line([(360,ay),(500,ay)],fill=W,width=44); d.polygon([(480,ay-75),(570,ay),(480,ay+75)],fill=W)
import math
cx, cy, R = 770, ay, 150
P = [(cx + R * math.cos(math.radians(a)), cy + R * math.sin(math.radians(a))) for a in (-90, -30, 30, 90, 150, 210)]
d.line(P + [P[0]], fill=W, width=34, joint='curve')
for q in (P[1], P[3], P[5]):
    d.line([(cx, cy), q], fill=W, width=34)
for q in P + [(cx, cy)]:
    d.ellipse([q[0] - 17, q[1] - 17, q[0] + 17, q[1] + 17], fill=W)
out=sys.argv[1]
for s in (16,32,48,128,512): img.resize((s,s),Image.LANCZOS).save(f'{out}/icon{s}.png')
sh=Image.new('RGB',(760,540),(60,62,66)); a=Image.open(f'{out}/icon512.png'); sh.paste(a,(14,14),a)
for s,y in ((128,14),(48,170),(32,240),(16,300)):
    im=Image.open(f'{out}/icon{s}.png'); sh.paste(im,(560,y),im)
sh.save(f'{out}/folha.png')
