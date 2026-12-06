from nat2 import *
import pickle
a,b=arc(w1/2)[-1],arc(w2/2)[-1]; hexd=abs(a-b)*math.sqrt(3)
rows=pickle.load(open('rows.pkl','rb'))
import collections
best=collections.defaultdict(float)
for d,L,p,q in rows: best[int(L//5)]=max(best[int(L//5)],d)
print("max reach (hexes) by lattice-vector length bucket:",[(5*k,round(v,2)) for k,v in sorted(best.items())])
p,q=1,1; out=[]
for _ in range(13):
    p,q=p+q,p
    v=p*w1+q*w2; z=arc(v/2,per=400); out.append((p,q,abs(v),abs(z[-1])/hexd,abs(np.diff(z)).sum()/hexd))
    print("v=(%d,%d) |v|=%.0f  end centre %.2f hexes away  curve length %.0f hexes"%out[-1],flush=True)
x=np.log([o[2] for o in out[4:]]); y=[o[3] for o in out[4:]]; m,c=np.polyfit(x,y,1)
print("fit: reach = %.2f*ln|v| %+.2f  ->  12 hexes needs |v| ~ %.1e"%(m,c,math.exp((12-c)/m)))
