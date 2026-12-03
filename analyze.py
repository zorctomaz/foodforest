import json, math
import numpy as np
s=open('dem2.txt').read().strip()
nx,ny=57,102; E0,N0=501305,81405
h=np.array([340+int(s[i:i+2],36)/10 for i in range(0,len(s),2)]).reshape(ny,nx)
P=json.load(open('parcel.json'))['ring']
def inside(x,y,poly=P):
    c=False
    for k in range(len(poly)-1):
        x1,y1=poly[k];x2,y2=poly[k+1]
        if (y1>y)!=(y2>y) and x < (x2-x1)*(y-y1)/(y2-y1)+x1: c=not c
    return c
A=0
for k in range(len(P)-1): A+=P[k][0]*P[k+1][1]-P[k+1][0]*P[k][1]
print('area m2',abs(A)/2)
xs=[];ys=[];zs=[]
for j in range(ny):
  for i in range(nx):
    x=E0+2*i+1;y=N0+2*j+1
    if inside(x,y): xs.append(x);ys.append(y);zs.append(h[j,i])
xs=np.array(xs);ys=np.array(ys);zs=np.array(zs)
M=np.c_[xs-xs.mean(),ys-ys.mean(),np.ones(len(xs))]
a,b,c=np.linalg.lstsq(M,zs,rcond=None)[0]
sl=math.hypot(a,b);az=(math.degrees(math.atan2(-a,-b)))%360
print('n',len(zs),'zmin',zs.min(),'zmax',zs.max(),'slope%',sl*100,'deg',math.degrees(math.atan(sl)),'downhill az',az)
# per-band along N
for lo in range(81430,81590,20):
  m=(ys>=lo)&(ys<lo+20)
  if m.sum()>3:
    M2=np.c_[xs[m]-xs[m].mean(),ys[m]-ys[m].mean(),np.ones(m.sum())]
    a2,b2,_=np.linalg.lstsq(M2,zs[m],rcond=None)[0]
    print(lo,'n',m.sum(),'z',round(zs[m].min(),1),round(zs[m].max(),1),'slope%',round(math.hypot(a2,b2)*100),'az',round(math.degrees(math.atan2(-a2,-b2))%360))
# whole window slope
gy,gx=np.gradient(h,2,2)
print('window min max',h.min(),h.max())
