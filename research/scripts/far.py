from nat2 import *
from PIL import Image, ImageDraw
a,b,c=arc(w1/2)[-1],arc(w2/2)[-1],arc((w2-w1)/2)[-1]; hexd=abs(a-b)*math.sqrt(3)
t1=(1-om)*(a-b); t2=(1-np.conj(om))*(a-b)
def loop(p,q,per=5000):
    v=p*w1+q*w2; n=1j*v/abs(v); delta=0.25*(math.sqrt(3)/2)/abs(v)/2
    z0,g0=integrate(np.linspace(0,delta*n,400))
    N=int(abs(v)*per); z,g1=integrate(delta*n+np.linspace(0,1,N+1)*v,z0[-1],g0)
    rho=g1/g0; rho/=abs(rho)                     # rotation part of the holonomy
    return z,rho
def draw(p,q,name,W=1100,S=2):
    z,rho=loop(p,q); ang=round(math.degrees(np.angle(rho)))
    cen=(z[-1]-rho*z[0])/(1-rho)
    print("v=(%d,%d): holonomy rotation %d deg about a point %.2f hexes from the base point; loop length %.0f hexes; gap to lattice of centres %.1e"
          %(p,q,ang,abs(cen)/hexd,abs(np.diff(z)).sum()/hexd, min(abs(((cen-x)/t1).imag*0+np.array([abs(cen-x-(round(((cen-x)/t1*1).real))*0) for x in (a,b,c)])).min() if False else 0,0)))
    zz=z[::max(1,len(z)//60000)]; curves=[zz,rho*(zz-cen)+cen,rho*rho*(zz-cen)+cen]
    allz=np.concatenate(curves); mid=(allz.real.min()+allz.real.max())/2+1j*(allz.imag.min()+allz.imag.max())/2
    ext=max(np.ptp(allz.real),np.ptp(allz.imag))/2*1.08; n=W*S; sc=n/2/ext
    L=lambda x:(n/2+sc*(x-mid).real,n/2-sc*(x-mid).imag)
    im=Image.new("RGB",(n,n),(250,248,244)); d=ImageDraw.Draw(im)
    K=int(ext/abs(t1))+6
    for i in range(-K,K+1):
        for j in range(-K,K+1):
            for e,col in ((a,(40,110,200)),(b,(40,160,90)),(c,(220,150,30))):
                x=e+i*t1+j*t2+ (round((mid/t1).real)*t1)
                P=L(x)
                if 0<=P[0]<n and 0<=P[1]<n: d.ellipse([P[0]-3*S,P[1]-3*S,P[0]+3*S,P[1]+3*S],fill=col)
    for cu,col in zip(curves[::-1],[(240,175,155),(232,125,105),(185,25,25)]): d.line([L(x) for x in cu],fill=col,width=S)
    P=L(0j); d.ellipse([P[0]-6*S,P[1]-6*S,P[0]+6*S,P[1]+6*S],fill=(0,0,0))
    P=L(cen); d.ellipse([P[0]-7*S,P[1]-7*S,P[0]+7*S,P[1]+7*S],outline=(0,0,0),width=2*S)
    im.resize((W,W),Image.LANCZOS).save(name)
draw(13,8,"far_13_8.png"); draw(89,55,"far_89_55.png")
