import numpy as np, math, json, sys, time
w1=1+0j; w2=np.exp(1j*np.pi/3); om=np.exp(2j*np.pi/3)
def lat(R):
    n=int(R)+2; ii,jj=np.meshgrid(np.arange(-n,n+1),np.arange(-n,n+1)); L=(ii*w1+jj*w2).ravel(); return L[abs(L)<=R+1e-9]
LAT=lat(3.5); BIG=lat(120.0); BIG=BIG[abs(BIG)>1e-9]; INNER=LAT[abs(LAT)>1e-9]
T6=(BIG**-6).sum()-(INNER**-6).sum(); T12=(BIG**-12).sum()-(INNER**-12).sum()
Minv=np.linalg.inv(np.array([[w1.real,w2.real],[w1.imag,w2.imag]]))
def wpp(u):
    a=Minv[0,0]*u.real+Minv[0,1]*u.imag; b=Minv[1,0]*u.real+Minv[1,1]*u.imag
    u=u-(np.round(a)*w1+np.round(b)*w2); out=np.empty(len(u),complex)
    for k in range(0,len(u),40000):
        x=u[k:k+40000]; out[k:k+40000]=(-2/(x[:,None]-LAT[None])**3).sum(1)-20*x**3*T6-110*x**9*T12
    return out
C0=-2**(-1/3)
def simpson(u0,du,N,z0,g_prev):
    """integrate p'^(-1/3) from u0 along N intervals of complex step du; returns z at interval ends, last g"""
    us=u0+du*(np.arange(2*N+1)/2)
    if g_prev is None:                      # starts at the pole u=0, where the integrand is 0
        f=wpp(us[1:]); g=np.concatenate([[0],abs(f)**(-1/3)*np.exp(-1j*np.unwrap(np.angle(f))/3)])
    else:
        f=wpp(us); g=abs(f)**(-1/3)*np.exp(-1j*np.unwrap(np.angle(f))/3)
    target=C0*us[1] if g_prev is None else g_prev
    ref=g[1] if g_prev is None else g[0]
    k=int(np.argmin([abs(ref*om**j-target) for j in range(3)])); g=g*om**k
    inc=(g[0:-1:2]+4*g[1::2]+g[2::2])*(du/6)
    return z0+np.concatenate([[0],np.cumsum(inc)]), g[-1], g[0]
def arc_end(h):
    N=6000; x=np.linspace(0,1,2*N+1); s=1-(1-x)**3; us=s*h
    f=wpp(us[1:-1]); g=abs(f)**(-1/3)*np.exp(-1j*np.unwrap(np.angle(f))/3)
    k=int(np.argmin([abs(g[0]*om**j-C0*us[1]) for j in range(3)])); g=g*om**k
    w=3*(1-x[1:-1])**2*h/(2*N); return (g*w).sum()
a,b,c=arc_end(w1/2),arc_end(w2/2),arc_end((w2-w1)/2); s=(abs(a-b)+abs(b-c)+abs(c-a))/3
print("centre spacing",abs(a-b),abs(b-c),abs(c-a),flush=True)
rotn=np.exp(-1j*np.angle(a))/s; norm=lambda z:z*rotn
A,B,C=norm(a),norm(b),norm(c)
out={"a":[A.real,A.imag],"e1":[(B-A).real,(B-A).imag],"e2":[(C-A).real,(C-A).imag],"Q":2000,"loops":[]}
p,q=1,1
for step in range(1,12):
    p,q=p+q,p; t0=time.time()
    v=p*w1+q*w2; n=1j*v/abs(v); delta=(math.sqrt(3)/8)/abs(v)
    z0,g0,_=simpson(0j,delta*n/200,200,0j,None)
    h=min(delta/14,1.5e-3); N=int(math.ceil(abs(v)/h))
    z,g1,gstart=simpson(delta*n,v/N,N,z0[-1],g0)
    rho=g1/gstart; ang=math.degrees(np.angle(rho)); rho_exact=om if ang>0 else np.conj(om)
    cen=(z[-1]-rho_exact*z[0])/(1-rho_exact)
    # nearest true centre
    Z=norm(cen); m_,n_=np.linalg.solve(np.array([[out["e1"][0],out["e2"][0]],[out["e1"][1],out["e2"][1]]]),[Z.real-A.real,Z.imag-A.imag])
    Zs=A+round(m_)*(B-A)+round(n_)*(C-A); err_c=abs(Z-Zs)
    zn=norm(z); end_target=rho_exact*(zn[0]-Zs)+Zs; gap=end_target-zn[-1]
    L=np.concatenate([[0],np.cumsum(abs(np.diff(zn)))]); zn=zn+gap*(L/L[-1])       # close the tiny gap exactly
    # decimate by turning angle / chord length
    e=np.diff(zn); turn=np.abs(np.angle(e[1:]/e[:-1])); ct=np.concatenate([[0,0],np.cumsum(turn)])
    keep=[0]; lastT=0.0; lastL=0.0
    stride=max(1,len(zn)//400000)
    for i in range(stride,len(zn)-1,stride):
        if ct[i]-lastT>0.10 or L[i]-lastL>0.12: keep.append(i); lastT=ct[i]; lastL=L[i]
    keep.append(len(zn)-1); P=zn[keep]
    Q=out["Q"]; xi=np.round(P.real*Q).astype(int); yi=np.round(P.imag*Q).astype(int)
    pts=[int(xi[0]),int(yi[0])]+[int(t) for pair in zip(np.diff(xi),np.diff(yi)) for t in pair]
    out["loops"].append({"p":p,"q":q,"n":p+q,"rot":1 if ang>0 else -1,"c":[float(Zs.real),float(Zs.imag)],"len":float(L[-1]),"pts":pts})
    print("(%d,%d) n=%d  angle %.3f  centre off lattice by %.4f  closure gap %.4f  reach %.2f  length %.0f  points %d  %.0fs"
          %(p,q,p+q,ang,err_c,abs(gap),abs(Zs),L[-1],len(P),time.time()-t0),flush=True)
json.dump(out,open("data.json","w"),separators=(",",":"))
