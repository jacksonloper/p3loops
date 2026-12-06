import random, sys
from fg import INV, ENTER, EXIT, ARC, reduce, cyc, SIMPLE, predicted, theta, crosses, rand_reduced
def inv(w): return ''.join(INV[c] for c in reversed(w))
def realise(w, extra=3, allsol=False):
    """Non-crossing closed loop through base point P (a marked point on side N = side E),
    whose side itinerary freely reduces to w. Hairpins N->N / E->E are allowed only around P.
    Returns (order, chords, itinerary) or None. Tries shortest itineraries first."""
    w=reduce(w)
    def th(order,pt):
        side,pid=pt; lst=order[ARC[side]]; return theta(side,lst.index(pid),len(lst))
    def ok(order,chords):
        cs=[(th(order,a),th(order,b)) for a,b in chords]
        return all(not crosses(c,cs[-1]) for c in cs[:-1])
    for T in range(max(0,len(w)-2), len(w)+2*extra+1):
        found=[]
        def rec(cur,order,chords,W,left):
            if found and not allsol: return
            R=reduce(W)
            # close at P from the N side (no letter) or from the E side (letter e)
            for side,add in (('N',''),('E','e')):
                if left==0 and cur[0]!=side and reduce(R+add)==w:
                    ch=chords+[(cur,(side,'P'))]
                    if ok(order,ch): found.append((order,ch,W+add)); return None if not allsol else None
            if left==0: return
            for l in 'nesw':
                R2=reduce(R+l)
                if len(reduce(inv(R2)+w))>left: continue      # cannot get back to w in time
                ex=EXIT[l]; hair=(ex==cur[0])
                if hair and (ex not in 'NE' or cur[1]=='P'): continue
                arc=ARC[ex]; lst=order[arc]; pid=len(chords)
                for g in range(len(lst)+1):
                    l2=lst[:g]+[pid]+lst[g:]
                    if hair:
                        a,b,p=l2.index(cur[1]),g,l2.index('P')
                        if not (min(a,b)<p<max(a,b)): continue
                    o2=dict(order); o2[arc]=l2; ch=chords+[(cur,(ex,pid))]
                    if ok(o2,ch): rec((ENTER[l],pid),o2,ch,W+l,left-1)
                    if found and not allsol: return
        rec(('N','P'),{'A':['P'],'B':[]},[],'',T)
        if (allsol or not found) and T>=1: rec(('E','P'),{'A':['P'],'B':[]},[],'n',T-1)
        if found: return found if allsol else found[0]
    return None
if __name__=="__main__":
    random.seed(11); tot=agree=0; fp=fn=0; extras={}
    for _ in range(600):
        if random.random()<0.5:
            g=rand_reduced(random.randint(0,3)); w=reduce(g+random.choice(sorted(SIMPLE))+inv(g))
        else: w=rand_reduced(random.randint(1,7))
        if not w: continue
        s=realise(w); p=predicted(w); tot+=1; agree+=(bool(s)==p)
        if s and not p: fp+=1; print("drawn but not predicted:",w,s[2])
        if p and not s: fn+=1; print("predicted but not drawn:",w) if fn<6 else None
        if s: k=len(s[2])-len(w); extras[k]=extras.get(k,0)+1
    print("words",tot,"agree",agree,"predicted-not-drawn",fn,"drawn-not-predicted",fp,"extra letters used",sorted(extras.items()))
