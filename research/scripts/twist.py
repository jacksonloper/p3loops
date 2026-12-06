import numpy as np
from PIL import Image
t1=np.sqrt(3)*np.exp(-1j*np.pi/2); t2=np.sqrt(3)*np.exp(1j*np.pi/6)
def nearest_lattice(z):
    M=np.array([[t1.real,t2.real],[t1.imag,t2.imag]]); Mi=np.linalg.inv(M)
    a=Mi[0,0]*z.real+Mi[0,1]*z.imag; b=Mi[1,0]*z.real+Mi[1,1]*z.imag
    best=None
    for da in (0,1):
        for db in (0,1):
            i=np.floor(a)+da; j=np.floor(b)+db; c=i*t1+j*t2; d=np.abs(z-c)
            if best is None: best=(d,i,j,c)
            else:
                m=d<best[0]; best=(np.where(m,d,best[0]),np.where(m,i,best[1]),np.where(m,j,best[2]),np.where(m,c,best[3]))
    return best[1],best[2],best[3]
def untwist(z,tau,rho=0.5):
    i,j,c=nearest_lattice(z); w=z-c; out=z.copy()
    # type A: hexagon centres; types B,C: hexagon vertices at angles 240+120k and 180+120k
    k=np.round((np.angle(w)-np.pi)/(np.pi/3)); v=c+np.exp(1j*(np.pi+k*np.pi/3))
    typ=np.where(np.abs(w)<rho,0,np.where(k%2==0,2,1)); cen=np.where(np.abs(w)<rho,c,v)
    r=np.abs(z-cen); s=np.clip(1-r/rho,0,1); f=s*s*(3-2*s)
    ang=-2*np.pi*np.choose(typ,tau)*f
    return cen+(z-cen)*np.exp(1j*ang)
def tile(z):
    i,j,c=nearest_lattice(z); w=z-c
    k=np.floor(((np.angle(w)-np.pi)%(2*np.pi))/(2*np.pi/3)).astype(int)%3
    return i.astype(int),j.astype(int),k
def panel(tau,W=520,ext=3.2,S=2):
    n=W*S; x=np.linspace(-ext,ext,n); X,Y=np.meshgrid(x,-x); z=(X+1j*Y)-0.5-0.4j
    i,j,k=tile(untwist(z,tau))
    pal=np.array([[62,98,170],[178,84,70],[84,150,104]],dtype=float)
    shade=0.86+0.14*(((i+2*j)%3)/2.0)
    img=pal[k]*shade[...,None]
    img[(i==0)&(j==0)&(k==0)]=[250,246,236]
    # centres
    ii,jj,c=nearest_lattice(z); w=z-c; kk=np.round((np.angle(w)-np.pi)/(np.pi/3)); v=c+np.exp(1j*(np.pi+kk*np.pi/3))
    img[np.abs(w)<0.035]=[20,20,20]; img[np.abs(z-v)<0.035]=[20,20,20]
    return Image.fromarray(img.astype(np.uint8)).resize((W,W),Image.LANCZOS)
taus=[(0,0,0),(1.0,0,0),(1.0,1.0,1.0),(2.0,-1.5,0.75)]
sheet=Image.new("RGB",(4*520+30,520),(255,255,255))
for n,t in enumerate(taus): sheet.paste(panel(t),(n*530,0))
sheet.save("twist.png")
