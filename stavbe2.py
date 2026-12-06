# Objekti: kataster stavb GURS (STAVBE_OBRIS + višine) in DTM stavbe, ki jih kataster nima
# (vir DTM: model Zidanica Korita 861, izhodišče E 501392,73 / N 81510,65, višine glede na 365,86 m).
import json, math
from shapely.geometry import Polygon
from shapely import affinity
R=json.load(open('plan_raw.json'));cx,cy=R['cx'],R['cy'];HB=350.0
P=Polygon(json.load(open('parcel.json'))['ring'])
K=json.load(open('stavbe.json'))
GURS={1180:(363.1,358.1,1,'lesena stavba, 1 etaža, 2017'),1085:(None,None,1,'lesena stavba, 2004'),678:(360.4,353.1,1,'zidana stavba, 2 etaži, 1982'),
      734:(390.2,384.4,1,'stavba, 2 etaži, 1982'),735:(383.7,376.2,1,'stavba, 2 etaži, 1995'),1090:(384.4,379.2,1,'stavba, 3 etaže, 2001')}
E0,N0,F=501392.73,81510.65,365.86
sc=lambda pts:[[round(e-cx,2),round(-(n-cy),2)] for e,n in pts]
def quad(g):
    rr=g.minimum_rotated_rectangle;return list(rr.exterior.coords)[:4]
out=[]
def add(g,ring,kap,slem,label,src):
    if g.distance(P)>60: return
    band=g.buffer(5,quad_segs=4)
    out.append({'src':src,'ring':sc(ring),'quad':sc(quad(g)),'band':sc(list(band.exterior.coords)[:-1]),
      'kap':round(kap-HB,2) if kap else None,'slem':round(slem-HB,2) if slem else None,'t':label,'on':g.intersects(P)})
for s in K:
    g=Polygon(s['r']);h2,h3,fa,t=GURS[s['st']]
    q=quad(g);a=math.dist(q[0],q[1]);b=math.dist(q[1],q[2]);half=min(a,b)/2
    if h2:
        rise=min(half*math.tan(math.radians(45)),max(half*math.tan(math.radians(22)),h2-(h3+2.6*fa)));kap=h2-rise
    else: kap=slem=None
    add(g,s['r'][:-1],kap,h2,f"Objekt št. {s['st']} · {t}",'kataster')
for b in json.load(open('dtm_bld.json')):
    r=[(E0+x,N0-z) for x,z in b['p']];g=Polygon(r)
    if any(Polygon(k['r']).intersection(g).area>0.3*g.area for k in K): continue
    add(g,r,b['kap']+F,b['slem']+F,'Objekt (DTM, ni v katastru stavb)','DTM')
d=json.load(open('data.json'));d['buildings']=out
json.dump(d,open('data.json','w'),ensure_ascii=False,separators=(',',':'))
for o in out: print(o['src'],o['on'],o['kap'],o['slem'],o['t'][:40])
