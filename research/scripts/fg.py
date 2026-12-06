import random, math, sys
INV={'n':'e','e':'n','s':'w','w':'s'}; ENTER={'n':'E','e':'N','s':'W','w':'S'}; EXIT={'n':'N','e':'E','s':'S','w':'W'}
ARC={'N':'A','E':'A','S':'B','W':'B'}
def reduce(w):
    o=[]
    for c in w:
        if o and INV[o[-1]]==c: o.pop()
        else: o.append(c)
    return ''.join(o)
def cyc(w):
    w=reduce(w)
    while len(w)>1 and INV[w[0]]==w[-1]: w=w[1:-1]
    return w
SIMPLE={'n','e','s','w','ns','sn','we','ew'}
def predicted(w): return cyc(w) in SIMPLE
def theta(side,r,m):
    t=(r+1)/(m+1); return {'N':t,'E':2-t,'S':2+t,'W':4-t}[side]
def crosses(c1,c2):
    a,b=sorted(c1); c,d=c2
    if len({a,b,c,d})<4: return False
    return (a<c<b)!=(a<d<b)
def realise(w,limit=3):
    """non-crossing closed loop with side itinerary w, base point free in the interior.
    returns solutions (order, chords); chords[0] is the chord through the base point."""
    w=reduce(w)
    if not w: return []
    L=len(w); sols=[]
    def th(order,pt):
        side,pid=pt; lst=order[ARC[side]]; return theta(side,lst.index(pid),len(lst))
    def ok(order,chords):
        cs=[(th(order,a),th(order,b)) for a,b in chords]
        return all(not crosses(c,cs[-1]) for c in cs[:-1])
    def rec(i,order,chords):
        if len(sols)>=limit: return
        if i==L:
            ch=chords+[((ENTER[w[L-1]],L-1),(EXIT[w[0]],0))]   # through the base point
            if ok(order,ch): sols.append((order,[ch[-1]]+ch[:-1]))
            return
        arc=ARC[EXIT[w[i]]]; lst=order[arc]
        for g in range(len(lst)+1):
            o2=dict(order); o2[arc]=lst[:g]+[i]+lst[g:]
            if i==0: rec(1,o2,chords); continue
            if EXIT[w[i]]==ENTER[w[i-1]]: return
            ch=chords+[((ENTER[w[i-1]],i-1),(EXIT[w[i]],i))]
            if ok(o2,ch): rec(i+1,o2,ch)
    rec(0,{'A':[],'B':[]},[])
    return sols
def rand_reduced(k):
    w=''
    while len(w)<k:
        c=random.choice('nesw')
        if w and INV[w[-1]]==c: continue
        w+=c
    return w
if __name__=="__main__":
    random.seed(7); agree=0; tot=0; pos=0; multi=0
    for _ in range(3000):
        if random.random()<0.5:
            g=rand_reduced(random.randint(0,4)); core=random.choice(sorted(SIMPLE)); w=reduce(g+core+''.join(INV[c] for c in reversed(g)))
        else: w=rand_reduced(random.randint(1,9))
        if not w: continue
        s=realise(w); p=predicted(w); tot+=1; agree+=(bool(s)==p); pos+=bool(s); multi+=len(s)>1
        if bool(s)!=p and tot-agree<=8: print("MISMATCH",w,cyc(w),len(s))
    print("words",tot,"agree",agree,"realisable",pos,"with >1 drawing",multi)
