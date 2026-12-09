"""Ship lengths: labelled outline vs point object at several lower thresholds, to see what the M1 length check measures."""
import sys, csv, numpy as np
from osgeo import gdal
from scipy import ndimage
gdal.UseExceptions()
R='C:/Users/benny/OneDrive/Documents/Github/sentinel1-ship-detection/'
sys.path.insert(0,R+'tools'); from points import objects, axes
D='H:/temp/s1-data/m1-rerun/'
outline=gdal.Open(R+'checks/labels_S1D_20261207.tif').ReadAsArray().astype(np.int32)
targets=gdal.Open(D+'targets.tif').ReadAsArray()==1
z=gdal.Open(D+'score.tif').ReadAsArray()
rows=list(csv.DictReader(open(R+'checks/labels_S1D_20261207.csv')))
kind={int(r['id']):r['label'] for r in rows}; obj={int(r['id']):int(r['object']) for r in rows}
ships=sorted({obj[i] for i in kind if kind[i]=='ship'})
res={}
for zl in (5,10,20,40,80):
    lab,n=objects(targets,z,zl,10)
    for t in ships:
        m=np.isin(outline,[i for i in obj if obj[i]==t])
        on=set(np.unique(lab[m]))-{0}
        L=[]
        for o in on:
            rr,cc=np.nonzero(lab==o) if False else (None,None)
        # faster: bounding slice
        rr,cc=np.nonzero(m); sl=(slice(rr.min()-60,rr.max()+60),slice(cc.min()-60,cc.max()+60))
        lb=lab[sl]; L=[]
        for o in sorted(on):
            r2,c2=np.nonzero(lb==o); L.append(round(axes(r2,c2)[0]*10))
        res.setdefault(t,{})['out']=round(axes(rr,cc)[0]*10)
        res[t][zl]=L
    del lab
print('ship | outline m | object length m at z_low 5,10,20,40,80')
w10=0; n1=0
for t in ships:
    r=res[t]; print(t,r['out'],[r[k] for k in (5,10,20,40,80)])
for zl in (5,10,20,40,80):
    single=[t for t in ships if len(res[t][zl])==1]
    within=[t for t in single if abs(res[t][zl][0]-res[t]['out'])<=0.2*res[t]['out']]
    print(f'z_low {zl}: single-point ships {len(single)}, within 20% of outline {len(within)}')
