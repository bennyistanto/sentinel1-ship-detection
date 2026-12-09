"""Re-score the M1 detections (targets.tif, score.tif, targets.gpkg) against labelled outlines under several rules."""
import sys, csv
import numpy as np
from osgeo import gdal, ogr
from scipy import ndimage
gdal.UseExceptions()
R='C:/Users/benny/OneDrive/Documents/Github/sentinel1-ship-detection/'
sys.path.insert(0, R+'tools'); from points import objects
D='H:/temp/s1-data/m1-rerun/'
outline=gdal.Open(R+'checks/labels_S1D_20261207.tif').ReadAsArray().astype(np.int32)
targets=gdal.Open(D+'targets.tif').ReadAsArray()
sea=targets!=255; targets=targets==1
z=gdal.Open(D+'score.tif').ReadAsArray()
dist=gdal.Open(D+'distance.tif').ReadAsArray()
lab,n=objects(targets,z,10,10)
del z
gt=(638910.0,10.0,0,331830.0,0,-10.0)
# point positions from gpkg
DS=ogr.Open(D+'targets.gpkg'); L=DS.GetLayer()
pts=[(f['x'],f['y'],f['pixels']) for f in L]
prc=[(int((y-gt[3])/gt[5]), int((x-gt[0])/gt[1])) for x,y,_ in pts]
# map each gpkg point to its lab object (via centroid pixel or nearest object pixel)
ids=np.arange(1,69)
dil=ndimage.binary_dilation(targets, np.ones((3,3)))
def table(labfile, objmap=None, name=''):
    rows=list(csv.DictReader(open(labfile)))
    kind={int(r['id']):r['label'] for r in rows}
    obj={int(r['id']):int(r.get('object') or r['id']) for r in rows}
    if objmap: obj.update(objmap)
    groups={}
    for i,o in obj.items(): groups.setdefault(o,[]).append(i)
    res={}
    for o,members in groups.items():
        k=kind[o] if o in kind and kind[o]==kind[members[0]] else kind[members[0]]
        m=np.isin(outline, members)
        rr,cc=np.nonzero(m)
        r0,r1,c0,c1=rr.min(),rr.max()+1,cc.min(),cc.max()+1
        sl=(slice(max(r0-12,0),r1+12),slice(max(c0-12,0),c1+12))
        mm=m[sl]; t=targets[sl]; dd=dil[sl]; lb=lab[sl]
        mm1=ndimage.binary_dilation(mm,np.ones((3,3)))
        inbuf=not sea[sl][mm].any()
        ptsin=[j for j,(r,c) in enumerate(prc) if sl[0].start<=r<sl[0].stop and sl[1].start<=c<sl[1].stop and mm[r-sl[0].start,c-sl[1].start]]
        ptsnear=[j for j,(r,c) in enumerate(prc) if sl[0].start<=r<sl[0].stop and sl[1].start<=c<sl[1].stop and mm1[r-sl[0].start,c-sl[1].start]]
        objs_on=set(np.unique(lb[mm]))-{0}
        cover_pts=(lb[mm]>0).mean()
        res[o]=dict(kind=k,npx=int(mm.sum()),inbuf=inbuf,
            R0=bool(dd[mm].any()), R1=bool(t[mm].any()), tfrac=float(t[mm].mean()),
            pt_in=len(ptsin), pt_near=len(ptsnear), objs_on=len(objs_on), cover=float(cover_pts),
            dist=int(dist[sl][mm].min()))
    return res
def summ(res,title):
    print('\n==',title)
    print('kind | n | R0 dilated-touch (M1 rule) | R1 target px on outline | R2 >=50% of outline target px | R3 point centre inside outline | R3b centre within 1 px | R4 point object covers >=50% outline')
    for k in ('ship','small','clutter','unsure'):
        v=[r for r in res.values() if r['kind']==k and not r['inbuf']]
        if not v: continue
        print(k, len(v), sum(r['R0'] for r in v), sum(r['R1'] for r in v), sum(r['tfrac']>=.5 for r in v),
              sum(r['pt_in']>0 for r in v), sum(r['pt_near']>0 for r in v), sum(r['cover']>=.5 for r in v))
    return res
E=summ(table(R+'checks/labels_S1D_20261207.csv'),'existing labels (objects beyond 800 m buffer)')
print('existing labels inside 800 m buffer:',[ (o,r['kind'],r['dist']) for o,r in E.items() if r['inbuf']])
for o,r in sorted(E.items()):
    if r['kind'] in('ship','small'): print(o,r)
B=summ(table('blind_labels.csv',objmap={10:10,11:10,15:13,31:32,35:36,46:47,49:50}),'blind labels, objects as existing except 10+11 split from 9')
import json; json.dump({'existing':{str(k):v for k,v in E.items()},'blind':{str(k):v for k,v in B.items()}},open('rescore.json','w'),indent=0)
# points on nothing labelled
on=set(np.unique(lab[outline>0]))-{0}
free=[j for j,(r,c) in enumerate(prc) if lab[r,c] not in on]
print('\npoints whose object touches no outline:',len(free))
