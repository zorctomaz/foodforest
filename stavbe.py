# Objekti iz katastra stavb (GURS WFS SI.GURS.KN:STAVBE_OBRIS) + 5 m varovalni pas
import json
from shapely.geometry import Polygon
R=json.load(open('plan_raw.json'));cx,cy=R['cx'],R['cy']
P=Polygon(json.load(open('parcel.json'))['ring'])
info={1180:{'h':5.0,'t':'lesena stavba, 1 etaža, 2017'}}
out=[]
for s in json.load(open('stavbe.json')):
    b=Polygon(s['r']);band=b.buffer(5,quad_segs=4)
    if not band.intersects(P) and b.distance(P)>30: continue
    sc=lambda ring:[[round(e-cx,2),round(-(n-cy),2)] for e,n in ring]
    i=info.get(s['st'],{})
    out.append({'st':s['st'],'ring':sc(list(b.exterior.coords)[:-1]),'band':sc(list(band.exterior.coords)[:-1]),
      'h':i.get('h',4.5),'t':i.get('t',''),'on':b.intersects(P),'bandIn':round(band.intersection(P).area,1)})
d=json.load(open('data.json'));d['buildings']=out
json.dump(d,open('data.json','w'),ensure_ascii=False,separators=(',',':'))
for o in out: print(o['st'],o['on'],o['bandIn'])
