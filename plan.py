import json, math, numpy as np
P=json.load(open('parcel.json'))['ring']
s=open('dem2.txt').read().strip()
nx,ny=57,102; E0,N0=501305,81405
H=np.array([340+int(s[i:i+2],36)/10 for i in range(0,len(s),2)]).reshape(ny,nx)
def hz(E,N):
    fx=(E-E0-1)/2; fy=(N-N0-1)/2
    i=int(np.clip(math.floor(fx),0,nx-2)); j=int(np.clip(math.floor(fy),0,ny-2))
    tx=fx-i; ty=fy-j
    return (H[j,i]*(1-tx)*(1-ty)+H[j,i+1]*tx*(1-ty)+H[j+1,i]*(1-tx)*ty+H[j+1,i+1]*tx*ty)
def inside(x,y):
    c=False
    for k in range(len(P)-1):
        x1,y1=P[k];x2,y2=P[k+1]
        if (y1>y)!=(y2>y) and x<(x2-x1)*(y-y1)/(y2-y1)+x1: c=not c
    return c
def dseg(px,py,ax,ay,bx,by):
    dx,dy=bx-ax,by-ay; t=max(0,min(1,((px-ax)*dx+(py-ay)*dy)/(dx*dx+dy*dy)))
    return math.hypot(px-ax-t*dx,py-ay-t*dy)
def edge(x,y): return min(dseg(x,y,*P[k],*P[k+1]) for k in range(len(P)-1))
az=math.radians(146)  # downhill
dn=(math.sin(az),math.cos(az))   # downslope unit (E,N)
ct=(math.cos(az),-math.sin(az))  # along contour
cx=sum(p[0] for p in P[:-1])/(len(P)-1); cy=sum(p[1] for p in P[:-1])/(len(P)-1)
def toW(u,v): return (cx+u*ct[0]+v*dn[0], cy+u*ct[1]+v*dn[1])
items=[]
def ok(x,y,m,others,dmin):
    if not inside(x,y) or edge(x,y)<m: return False
    return all(math.hypot(x-o['E'],y-o['N'])>=dmin for o in others)
# canopy trees on contour rows
canopy=[]
for v in np.arange(-90,90,10.5):
    for u in np.arange(-60,60,1.0):
        x,y=toW(u,v)
        if ok(x,y,4.0,canopy,10.5): canopy.append({'E':x,'N':y,'v':v})
# low trees
low=[]
for v in np.arange(-90,90,5.25):
    for u in np.arange(-60,60,1.0):
        x,y=toW(u,v)
        if ok(x,y,3.0,canopy,6.5) and ok(x,y,3.0,low,6.0): low.append({'E':x,'N':y,'v':v})
shrubs=[]
for v in np.arange(-90,90,2.6):
    for u in np.arange(-60,60,0.8):
        x,y=toW(u,v)
        if ok(x,y,1.6,canopy,4.6) and ok(x,y,1.6,low,3.2) and ok(x,y,1.6,shrubs,2.6): shrubs.append({'E':x,'N':y,'v':v})
print(len(canopy),len(low),len(shrubs))
for t in canopy: print(round(t['E']-cx,1),round(t['N']-cy,1),round(hz(t['E'],t['N']),1))
json.dump({'canopy':canopy,'low':low,'shrubs':shrubs,'cx':cx,'cy':cy},open('plan_raw.json','w'))
