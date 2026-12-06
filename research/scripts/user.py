import cmath, math
from fg import reduce, cyc, INV
from PIL import Image, ImageDraw
raw="""n .3611111111111111 w .5909090909090909
s .5909090909090909 n .8611111111111112
e .8611111111111112 s .13636363636363635
w .13636363636363635 n .08333333333333333
e .08333333333333333 e .6944444444444444
n .6944444444444444 s .8636363636363636
w .8636363636363636 n .5277777777777778
e .5277777777777778 e .25
n .25 w .4090909090909091
s .4090909090909091 n .9722222222222222
e .9722222222222222 s .3181818181818182
w .3181818181818182 n .19444444444444445
e .19444444444444445 e .5833333333333334
n .5833333333333334 w .9545454545454546
s .9545454545454546 n .6388888888888888
e .6388888888888888 e .1388888888888889
n .1388888888888889 w .22727272727272727
s .22727272727272727 e .9166666666666666
n .9166666666666666 s .5
w .5 n .3055555555555556
e .3055555555555556 e .4722222222222222
n .4722222222222222 w .7727272727272727
s .7727272727272727 n .75
e .75 e .027777777777777776
n .027777777777777776 w .045454545454545456
s .045454545454545456 e .8055555555555556
n .8055555555555556 s .6818181818181818
w .6818181818181818 n .4166666666666667
n .4166666666666667 n .3611111111111111"""
ch=[(a.upper(),float(b),c.upper(),float(d)) for a,b,c,d in (l.split() for l in raw.split('\n'))]
NE=0j; NW=-1+0j; SE=cmath.rect(1,-math.pi/3); SW=NW+SE
def P(side,t): return {'N':NW+t*(NE-NW),'E':SE+t*(NE-SE),'S':SE+t*(SW-SE),'W':NW+t*(SW-NW)}[side]
TW={'N':'E','E':'N','S':'W','W':'S'}
W=''
for i,c in enumerate(ch):
    nxt=ch[(i+1)%len(ch)]
    crossed = (nxt[0]==TW[c[2]] and abs(nxt[1]-c[3])<1e-9)
    stay = (nxt[0]==c[2] and abs(nxt[1]-c[3])<1e-9)
    assert crossed or stay,(i,c,nxt)
    W+= c[2].lower() if crossed else '.'
print("itinerary:",W); w=reduce(W.replace('.','')); print("reduced:",w,"cyclically reduced:",cyc(w))
def segx(a,b,c,d):
    o=lambda p,q,r:((q-p).conjugate()*(r-p)).imag
    return o(a,b,c)*o(a,b,d)<-1e-12 and o(c,d,a)*o(c,d,b)<-1e-12
segs=[(P(c[0],c[1]),P(c[2],c[3])) for c in ch]
print("crossings among straight chords:",sum(segx(*segs[i],*segs[j]) for i in range(len(segs)) for j in range(i)))
def rot(c,deg): r=cmath.rect(1,math.radians(deg)); return (r,c-r*c)
comp=lambda F,G:(F[0]*G[0],F[0]*G[1]+F[1]); ap=lambda F,z:F[0]*z+F[1]
RHO={'n':rot(NE,-120),'e':rot(NE,120),'s':rot(SW,-120),'w':rot(SW,120)}
I=(1+0j,0j); F=I; lift=[]
for c,l in zip(ch,W):
    lift.append((ap(F,P(c[0],c[1])),ap(F,P(c[2],c[3]))))
    if l!='.': F=comp(F,RHO[l])
ang=round(math.degrees(cmath.phase(F[0])))%360
print("holonomy rotation",ang,"translation part",F[1],"centre",(F[1]/(1-F[0]) if ang else None))
frames={}; q=[I]; key=lambda F:(round(F[0].real,3),round(F[0].imag,3),round(F[1].real,3),round(F[1].imag,3)); frames[key(I)]=I
for Fr in q:
    for l in 'nesw':
        G=comp(Fr,RHO[l])
        if abs(G[1])<11 and key(G) not in frames: frames[key(G)]=G; q.append(G)
S=2; Wd,Ht=1500*S,800*S; im=Image.new("RGB",(Wd,Ht),(250,248,244)); d=ImageDraw.Draw(im)
L=lambda z,sc,ox,oy:(ox+sc*z.real,oy-sc*z.imag)
sc=330*S; ox,oy=500*S,200*S
d.polygon([L(z,sc,ox,oy) for z in (NW,NE,SE,SW)],outline=(60,60,60),width=2*S)
for i,(a,b) in enumerate(segs):
    c=int(200*i/len(segs)); d.line([L(a,sc,ox,oy),L(b,sc,ox,oy)],fill=(200-c,60,40+c),width=2*S)
pts=[a for a,b in lift]+[lift[-1][1]]
G=I; allp=[]
for j in range(3 if ang else 1):
    allp.append([ap(G,p) for p in pts]); G=comp(F,G)
flat=[p for l in allp for p in l]; mid=sum(flat)/len(flat); ext=max(abs(p-mid) for p in flat)
sc=350*S/(ext*1.1); ox,oy=1120*S-sc*mid.real,400*S+sc*mid.imag
for Fr in frames.values():
    for a,b in segs:
        A,B=L(ap(Fr,a),sc,ox,oy),L(ap(Fr,b),sc,ox,oy)
        if A[0]>745*S and B[0]>745*S: d.line([A,B],fill=(208,208,214),width=S)
    for c,col in ((NE,(40,110,200)),(SW,(40,160,90)),(NW,(220,150,30))):
        C=L(ap(Fr,c),sc,ox,oy)
        if C[0]>745*S: d.ellipse([C[0]-3*S,C[1]-3*S,C[0]+3*S,C[1]+3*S],fill=col)
for l,col in zip(reversed(allp),[(240,170,150),(230,120,100),(190,30,30)][-len(allp):]):
    d.line([L(p,sc,ox,oy) for p in l],fill=col,width=3*S)
p=L(pts[0],sc,ox,oy); d.ellipse([p[0]-6*S,p[1]-6*S,p[0]+6*S,p[1]+6*S],fill=(0,0,0))
im.resize((Wd//S,Ht//S),Image.LANCZOS).save("user.png")
