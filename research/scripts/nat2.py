import numpy as np, math
w1=1+0j; w2=np.exp(1j*np.pi/3); om=np.exp(2j*np.pi/3)
R=7; ii,jj=np.meshgrid(np.arange(-R,R+1),np.arange(-R,R+1)); LAT=(ii*w1+jj*w2).ravel(); LAT=LAT[abs(LAT)<R*0.8]
Minv=np.linalg.inv(np.array([[w1.real,w2.real],[w1.imag,w2.imag]]))
def wpp(u):
    a=Minv[0,0]*u.real+Minv[0,1]*u.imag; b=Minv[1,0]*u.real+Minv[1,1]*u.imag
    u=u-(np.round(a)*w1+np.round(b)*w2)          # reduce near the origin so a small symmetric sum is accurate
    out=np.empty(len(u),complex)
    for k in range(0,len(u),20000): out[k:k+20000]=(-2/(u[k:k+20000,None]-LAT[None])**3).sum(1)
    return out
C0=-2**(-1/3)
def integrate(us,z0=0j,g_prev=None):
    """cumulative integral of p'(u)^(-1/3) du along the polyline us (midpoint rule), continuous branch.
    g_prev: integrand value just before the start (for branch continuity); None means start at u=0."""
    mid=(us[1:]+us[:-1])/2; du=us[1:]-us[:-1]; f=wpp(mid)
    g=abs(f)**(-1/3)*np.exp(-1j*np.unwrap(np.angle(f))/3)
    target=C0*mid[0] if g_prev is None else g_prev
    k=np.argmin([abs(g[0]*om**j-target) for j in range(3)]); g=g*om**k
    return z0+np.concatenate([[0],np.cumsum(g*du)]), g[-1]
def arc(h,per=600):
    N=max(4000,int(abs(h)*per)); x=np.linspace(0,1,N+1); s=1-(1-x)**3
    return integrate(s*h)[0]
if __name__=="__main__":
    a,b,c=arc(w1/2)[-1],arc(w2/2)[-1],arc((w2-w1)/2)[-1]
    hexd=abs(a-b)*math.sqrt(3); print("centre spacing",abs(a-b),abs(b-c),abs(c-a),"hex spacing",hexd)
    rows=[]
    for p in range(0,41):
        for q in range(-40,41):
            if math.gcd(p,q)!=1 or (p==0 and q<0): continue
            v=p*w1+q*w2; e=arc(v/2,per=300)[-1]; rows.append((abs(e)/hexd,abs(v),p,q))
    rows.sort(key=lambda r:-r[0]); print("farthest:",[(round(r[0],1),r[2],r[3]) for r in rows[:12]])
    near=[r for r in rows if 11<r[0]<13.5]; near.sort(key=lambda r:r[1]); print("about 12 hexes, shortest vectors:",[(round(r[0],1),r[2],r[3],round(r[1],1)) for r in near[:8]])
    import pickle; pickle.dump(rows,open('rows.pkl','wb'))
