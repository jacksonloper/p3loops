import json, cmath, math, collections
NE=0j; NW=-1+0j; SE=cmath.rect(1,-math.pi/3); SW=NW+SE
def P(side,t): return {'n':NW+t*(NE-NW),'e':SE+t*(NE-SE),'s':SE+t*(SW-SE),'w':NW+t*(SW-NW)}[side]
TW={'n':'e','e':'n','s':'w','w':'s'}
def rot(c,deg): r=cmath.rect(1,math.radians(deg)); return (r,c-r*c)
comp=lambda F,G:(F[0]*G[0],F[0]*G[1]+F[1]); ap=lambda F,z:F[0]*z+F[1]
RHO={'n':rot(NE,-120),'e':rot(NE,120),'s':rot(SW,-120),'w':rot(SW,120)}
loops=json.load(open('loops.json')); rows=[]; kinds=collections.Counter()
for ch in loops:
    F=(1+0j,0j)
    for i,c in enumerate(ch):
        nxt=ch[(i+1)%len(ch)]
        if nxt[0]==TW[c[2]] and abs(nxt[1]-c[3])<1e-9: F=comp(F,RHO[c[2]])
        else: assert nxt[0]==c[2] and abs(nxt[1]-c[3])<1e-9
    start=P(ch[0][0],ch[0][1]); ang=round(math.degrees(cmath.phase(F[0])))%360; kinds[ang]+=1
    if ang==0: rows.append((len(ch),None,abs(ap(F,start)-start))); continue
    cen=F[1]/(1-F[0]); rows.append((len(ch),abs(cen-start),abs(ap(F,start)-start)))
print("loops",len(rows),"holonomy angles",dict(kinds))
best={}
for n,d,e in rows:
    if d is not None: best[n]=max(best.get(n,0),d)
run=0; out=[]
for n in sorted(best):
    if best[n]>run+1e-9: run=best[n]; out.append((n,round(run,2)))
print("record reach (centre distance from base, in nearest-centre spacings) and the chord count where first achieved:"); print(out)
