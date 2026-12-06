import random, math, sys, cmath
from PIL import Image, ImageDraw
from fg2 import *
seed=int(sys.argv[1]); random.seed(seed)
g=rand_reduced(3); core=random.choice(['n','s','ns']); w=reduce(g+core+inv(g))
sol=realise(w,extra=14); assert sol, w
order,chords,W=sol
print("g =",g," core =",core," word =",w," itinerary =",W," chords =",len(chords))
NE=0j; NW=-1+0j; SE=cmath.rect(1,-math.pi/3); SW=NW+SE
def pt(p):
    side,pid=p; lst=order[ARC[side]]; t=(lst.index(pid)+1)/(len(lst)+1)
    return {'N':NW+t*(NE-NW),'E':SE+t*(NE-SE),'S':SE+t*(SW-SE),'W':NW+t*(SW-NW)}[side]
def rot(c,deg): r=cmath.rect(1,math.radians(deg)); return (r, c-r*c)       # z -> r z + b
def comp(F,G): return (F[0]*G[0], F[0]*G[1]+F[1])
def ap(F,z): return F[0]*z+F[1]
RHO={'n':rot(NE,-120),'e':rot(NE,120),'s':rot(SW,-120),'w':rot(SW,120)}
for t in (0.2,0.7):   # check the gluings
    assert abs(ap(RHO['n'],SE+t*(NE-SE))-(NW+t*(NE-NW)))<1e-9 and abs(ap(RHO['s'],NW+t*(SW-NW))-(SE+t*(SW-SE)))<1e-9
# geometric check: no two chords cross inside the rhombus
def segx(a,b,c,d):
    def o(p,q,r): return ((q-p).conjugate()*(r-p)).imag
    return o(a,b,c)*o(a,b,d)<-1e-12 and o(c,d,a)*o(c,d,b)<-1e-12
segs=[(pt(a),pt(b)) for a,b in chords]
assert not any(segx(*segs[i],*segs[j]) for i in range(len(segs)) for j in range(i))
# develop
I=(1+0j,0j); F=I; k=0; lift=[]
if W[0]=='n' and chords[0][0]==('E','P'): F=RHO['n']; k=1
for a,b in chords:
    lift.append((ap(F,pt(a)),ap(F,pt(b))))
    if b[1]!='P': F=comp(F,RHO[W[k]]); k+=1
H=F if chords[-1][1][0]=='N' else comp(F,RHO['e'])
ang=round(math.degrees(cmath.phase(H[0])))%360; centre=H[1]/(1-H[0]) if ang else None
print("holonomy: rotation by",ang,"degrees about",centre, " start",lift[0][0]," end",lift[-1][1]," H(start)",ap(H,lift[0][0]))
# group orbit of frames
frames={}; q=[I]
def key(F): return (round(F[0].real,3),round(F[0].imag,3),round(F[1].real,3),round(F[1].imag,3))
frames[key(I)]=I
for Fr in q:
    for l in 'nesw':
        G=comp(Fr,RHO[l])
        if abs(G[1])<9 and key(G) not in frames: frames[key(G)]=G; q.append(G)
S=2; Wd,Ht=1500*S,760*S; im=Image.new("RGB",(Wd,Ht),(250,248,244)); d=ImageDraw.Draw(im)
def L(z,sc,ox,oy): return (ox+sc*z.real, oy-sc*z.imag)
# left: rhombus
sc=330*S; ox,oy=500*S,170*S
d.polygon([L(z,sc,ox,oy) for z in (NW,NE,SE,SW)],outline=(60,60,60),width=2*S)
for i,(a,b) in enumerate(segs):
    c=int(200*i/len(segs)); d.line([L(a,sc,ox,oy),L(b,sc,ox,oy)],fill=(200-c,60,40+c),width=2*S)
p=L(pt(('N','P')),sc,ox,oy); d.ellipse([p[0]-6*S,p[1]-6*S,p[0]+6*S,p[1]+6*S],fill=(0,0,0))
p=L(pt(('E','P')),sc,ox,oy); d.ellipse([p[0]-6*S,p[1]-6*S,p[0]+6*S,p[1]+6*S],outline=(0,0,0),width=2*S)
# right: wallpaper
mid=sum(a for a,b in lift)/len(lift); ext=max(abs(a-mid) for a,b in lift)
sc=min(330*S/(ext*1.15),150*S); ox,oy=1120*S-sc*mid.real,380*S+sc*mid.imag
d.rectangle([760*S,0,Wd,Ht],fill=(250,248,244))
clip=lambda P:(760*S<=P[0]<=Wd)
for Fr in frames.values():
    for a,b in segs:
        A,B=L(ap(Fr,a),sc,ox,oy),L(ap(Fr,b),sc,ox,oy)
        if clip(A) and clip(B): d.line([A,B],fill=(205,205,210),width=S)
    for c,col in ((NE,(40,110,200)),(SW,(40,160,90)),(NW,(220,150,30))):
        C=L(ap(Fr,c),sc,ox,oy)
        if clip(C): d.ellipse([C[0]-3*S,C[1]-3*S,C[0]+3*S,C[1]+3*S],fill=col)
for j,col in ((2,(240,170,150)),(1,(230,120,100)),(0,(190,30,30))):
    G=I
    for _ in range(j): G=comp(H,G)
    for a,b in lift: d.line([L(ap(G,a),sc,ox,oy),L(ap(G,b),sc,ox,oy)],fill=col,width=3*S)
p=L(lift[0][0],sc,ox,oy); d.ellipse([p[0]-6*S,p[1]-6*S,p[0]+6*S,p[1]+6*S],fill=(0,0,0))
im=im.resize((Wd//S,Ht//S),Image.LANCZOS); im.save("loop_%d.png"%seed)
