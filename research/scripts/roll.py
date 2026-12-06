from nat2 import *
import itertools
def e(v): return arc((v[0]*w1+v[1]*w2)/2,per=1500)[-1]
v1,v2=(1,0),(-1,1); add=lambda a,b:(a[0]+b[0],a[1]+b[1])
T0=(e(v1),e(v2),e(add(v1,v2))); s=abs(T0[0]-T0[1]); worst=0; n=0
for L in range(1,7):
    for W in itertools.product('LR',repeat=L):
        V=(v1,v2); T=T0
        for m in W:
            w=add(*V)
            if m=='L': V=(V[0],w); T=(T[0],T[2],T[0]+T[2]-T[1])
            else:      V=(w,V[1]); T=(T[2],T[1],T[1]+T[2]-T[0])
        num=e(add(*V)); worst=max(worst,abs(num-T[2])/s); n+=1
print("words tested",n,"; worst mismatch between rolled-triangle prediction and integrated end centre: %.4f of a side"%worst)
