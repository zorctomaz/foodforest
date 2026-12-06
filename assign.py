import json, math, numpy as np
from collections import Counter
exec(open('plan.py').read().split("items=[]")[0])  # reuse helpers
R=json.load(open('plan_raw.json'))
cx,cy=R['cx'],R['cy']
hb=350.0
def loc(E,N): return [round(E-cx,2), round(hz(E,N)-hb,2), round(-(N-cy),2)]
out={'trees':[],'swales':[]}
can=sorted(R['canopy'],key=lambda t:hz(t['E'],t['N']))
zone=lambda z:'A' if z<362 else ('B' if z<375 else 'C')
CAN={'A':['Jablana bobovec','Jablana kanadka','Jablana bobovec','Jablana kanadka','Jablana bobovec','Jablana carjevič'],
 'B':['Hruška tepka','Hruška viljamovka','Jablana krivopecelj','Jablana jonatan','Hruška tepka','Hruška viljamovka','Jablana krivopecelj','Jablana jonatan','Jablana boskop','Jablana boskop'],
 'C':['Češnja (sladka)','Češnja (sladka)','Jablana boskop']}
LOW={'A':['Češplja (domača)','Sibirska akacija (dušikovec)','Kutina','Goumi (dušikovec)','Češplja (domača)'],
 'B':['Vinogradniška breskev','Sibirska akacija (dušikovec)','Sliva renkloda','Mušmula','Goumi (dušikovec)','Kovačnik (Amelanchier)','Vinogradniška breskev','Mušmula'],
 'C':['Češplja (domača)','Goumi (dušikovec)','Kovačnik (Amelanchier)','Kutina','Češplja (domača)','Kovačnik (Amelanchier)']}
cnt={'A':0,'B':0,'C':0}
for t in can:
    z=hz(t['E'],t['N']);k=zone(z);sp=CAN[k][cnt[k]%len(CAN[k])];cnt[k]+=1
    out['trees'].append({'k':'canopy','sp':sp,'p':loc(t['E'],t['N']),'z':round(z,1)})
cnt={'A':0,'B':0,'C':0}
for t in sorted(R['low'],key=lambda t:hz(t['E'],t['N'])):
    z=hz(t['E'],t['N']);k=zone(z);sp=LOW[k][cnt[k]%len(LOW[k])];cnt[k]+=1
    out['trees'].append({'k':'low','sp':sp,'p':loc(t['E'],t['N']),'z':round(z,1)})
SHADE=['Črni ribez','Kosmulja','Rdeči ribez','Josta']
SUN={'A':['Aronija','Malina'],'B':['Malina','Aronija'],'C':['Malina','Aronija']}
hedge=['Leska','Dren','Šipek','Črni bezeg','Rakitovec']
i=j=0;sc={'A':0,'B':0,'C':0}
for t in R['shrubs']:
    d=edge(t['E'],t['N']); z=hz(t['E'],t['N']); k=zone(z)
    if d<2.4 and (z>376 or (t['E']-cx)<-5):
        out['trees'].append({'k':'hedge','sp':hedge[j%len(hedge)],'p':loc(t['E'],t['N']),'z':round(z,1)}); j+=1; continue
    nb=min(can,key=lambda c:math.hypot(c['E']-t['E'],c['N']-t['N']))
    dd=math.hypot(nb['E']-t['E'],nb['N']-t['N']); shaded = dd<4.9 or (dd<6.5 and t['N']>nb['N'])
    if shaded: sp=SHADE[i%4]; i+=1
    else: sp=SUN[k][sc[k]%len(SUN[k])]; sc[k]+=1
    out['trees'].append({'k':'shrub','sp':sp,'p':loc(t['E'],t['N']),'z':round(z,1)})
# swales: contour segments at level above each canopy row
rows={}
for t in R['canopy']: rows.setdefault(round(t['v'],2),[]).append(hz(t['E'],t['N']))
levels=sorted(set(round(np.mean(v)+1.2,1) for v in rows.values()))
# marching squares on H
for L in levels:
    segs=[]
    for jj in range(ny-1):
        for ii in range(nx-1):
            c=[H[jj,ii],H[jj,ii+1],H[jj+1,ii+1],H[jj+1,ii]]
            xy=[(ii,jj),(ii+1,jj),(ii+1,jj+1),(ii,jj+1)]
            pts=[]
            for k in range(4):
                a,b=c[k],c[(k+1)%4]
                if (a<L)!=(b<L):
                    t=(L-a)/(b-a); x0,y0=xy[k]; x1,y1=xy[(k+1)%4]
                    gx=x0+(x1-x0)*t; gy=y0+(y1-y0)*t
                    pts.append((E0+2*gx+1,N0+2*gy+1))
            if len(pts)==2:
                (e1,n1),(e2,n2)=pts; me,mn=(e1+e2)/2,(n1+n2)/2
                if inside(me,mn) and edge(me,mn)>1.2:
                    segs.append([round(e1-cx,2),round(L-hb,2),round(-(n1-cy),2),round(e2-cx,2),round(L-hb,2),round(-(n2-cy),2)])
    out['swales'].append({'L':L,'s':segs})
# --- herbs (začimbnice)
occ=[(t['p'][0],t['p'][2],{'canopy':4.2,'low':2.6,'shrub':1.3,'hedge':1.6}[t['k']]) for t in out['trees']]
herbs=[]
DRY=['Sivka','Žajbelj','Timijan','Origano','Šetraj','Rožmarin']
MOIST=['Drobnjak','Melisa','Peteršilj','Luštrek','Koper','Meta (v koritu)']
def free(x,z,r):
    if any(math.hypot(x-ox,z-oz)<orr+r for ox,oz,orr in occ): return False
    return all(math.hypot(x-h['p'][0],z-h['p'][2])>=1.4 for h in herbs)
# moist herbs: just uphill of swales (every 3rd segment)
di=0
for sw in out['swales']:
    for k,q in enumerate(sw['s']):
        if k%2: continue
        mx,mz=(q[0]+q[3])/2,(q[2]+q[5])/2
        # uphill direction = towards north-west: scene (-dn.E, +dn.N) => x:-0.56, z:-0.83
        for off in (0.9,1.6,-0.9):
          x,z=mx-0.56*off,mz-0.83*off
          E,N=x+cx,-z+cy
          if inside(E,N) and edge(E,N)>1.0 and free(x,z,0.1):
            break
        else: continue
        if True:
            herbs.append({'k':'herb','sp':MOIST[di%len(MOIST)],'p':loc(E,N),'z':round(hz(E,N),1)}); di+=1
# dry herbs: sunny open gaps
dj=0
for v in np.arange(-90,90,1.6):
    for u in np.arange(-60,60,1.6):
        E,N=toW(u,v)
        if not inside(E,N) or edge(E,N)<1.0: continue
        x,z=E-cx,-(N-cy)
        if free(x,z,0.7):
            herbs.append({'k':'herb','sp':DRY[dj%len(DRY)],'p':loc(E,N),'z':round(hz(E,N),1)}); dj+=1
out['trees']+=herbs
print('herbs',len(herbs),Counter(h['sp'] for h in herbs))
out['ring']=[[round(e-cx,2),round(-(n-cy),2)] for e,n in P]
out['grid']={'s':s,'nx':nx,'ny':ny,'x0':round(E0+1-cx,2),'z0':round(-(N0+1-cy),2),'d':2,'base':340,'hb':hb}
out['stats']={'area':3956,'zmin':354.2,'zmax':402.1,'slope':33,'deg':18,'az':149}
PP=json.load(open('parcel.json'))['parcels']
out['parcels']={k:[[round(e-cx,2),round(-(n-cy),2)] for e,n in v] for k,v in PP.items()}
from collections import Counter
print(Counter(t['k'] for t in out['trees']))
print(Counter(t['sp'] for t in out['trees']))
print([ (s['L'],len(s['s'])) for s in out['swales']])
json.dump(out,open('data.json','w'),ensure_ascii=False,separators=(',',':'))
