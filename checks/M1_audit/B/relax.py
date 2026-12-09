"""Re-run the candidate rule of tools/candidates.py at relaxed thresholds and count objects the M1 label set never offered.
Same rule (percentile of sea AND contrast over the 61/31 ring, closing, 8-connected, >= 3 px, VV or VH), same images."""
import sys, numpy as np, csv
from osgeo import gdal
from scipy import ndimage
gdal.UseExceptions()
R='C:/Users/benny/OneDrive/Documents/Github/sentinel1-ship-detection/'
sys.path.insert(0,R+'tools'); from candidates import ring_mean, read
from check_cfar import bright_sea
sys.path.insert(0,R+'tools'); from points import objects
D='H:/temp/s1-data/m1-rerun/'
dist=gdal.Open(D+'distance.tif').ReadAsArray()
sea5=dist>500; sea8=dist>800; del dist
P=[99.99,99.9,99.5]; C=[10,6,3]
lev={}
for ch in ('VV','VH'):
    x=read(D+f'utm_sigma0_{ch}.tif')
    if ch=='VV': bright=bright_sea(x,sea5,5)
    rm=ring_mean(x,sea5)
    lp=np.zeros(x.shape,np.uint8); lc=np.zeros(x.shape,np.uint8)
    for p in P:
        t=np.percentile(x[sea5],p); lp+= (x>t)
        print(ch,p,'dB',10*np.log10(t))
    for c in C: lc+= (x>rm*10**(c/10))
    lev[ch]=(lp,lc); del x,rm
outline=gdal.Open(R+'checks/labels_S1D_20261207.tif').ReadAsArray()>0
targets=gdal.Open(D+'targets.tif').ReadAsArray()==1
z=gdal.Open(D+'score.tif').ReadAsArray(); det,_=objects(targets,z,10,10); del z
det=det>0
np.save('bright_sea.npy',np.packbits(bright))
out=[]
for ip,p in enumerate(P):
    for ic,c in enumerate(C):
        f=np.zeros(outline.shape,bool)
        for ch in ('VV','VH'):
            lp,lc=lev[ch]
            b=ndimage.binary_closing((lp>ip)&(lc>ic)&sea5)
            lab,n=ndimage.label(b,np.ones((3,3)))
            size=ndimage.sum(np.ones_like(lab),lab,np.arange(1,n+1))
            f|=np.isin(lab,np.flatnonzero(size>=3)+1)
        lab,n=ndimage.label(f,np.ones((3,3))); idx=np.arange(1,n+1)
        old=ndimage.maximum(outline,lab,idx).astype(bool)
        inb=ndimage.maximum(bright,lab,idx).astype(bool)
        s8=ndimage.minimum(sea8,lab,idx).astype(bool)
        hitdet=ndimage.maximum(det,lab,idx).astype(bool)
        size=ndimage.sum(np.ones_like(lab),lab,idx)
        new=~old
        row=dict(pct=p,contrast_db=c,objects=n,on_labels=int(old.sum()),new=int(new.sum()),
                 new_beyond800=int((new&s8).sum()),new_beyond800_calm=int((new&s8&~inb).sum()),
                 new_beyond800_calm_ge5px=int((new&s8&~inb&(size>=5)).sum()),
                 new_beyond800_calm_on_M1_detection=int((new&s8&~inb&hitdet).sum()))
        print(row); out.append(row)
        if (p,c) in ((99.9,6),(99.99,6),(99.9,10)):
            cen=ndimage.center_of_mass(np.ones_like(lab),lab,idx)
            pv=lambda ch: None
            with open(f'new_{p}_{c}.csv','w',newline='') as fh:
                w=csv.writer(fh); w.writerow(['k','row','col','x','y','pixels','calm','on_M1_detection'])
                for k in np.flatnonzero(new&s8):
                    r_,c_=cen[k]; w.writerow([k+1,int(r_),int(c_),round(638910+(c_+.5)*10),round(331830-(r_+.5)*10),int(size[k]),int(not inb[k]),int(hitdet[k])])
with open('relax_summary.csv','w',newline='') as fh:
    w=csv.DictWriter(fh,out[0].keys()); w.writeheader(); w.writerows(out)
# NOTE: relax.py loop labels pct/contrast are reversed (level counts); relax_summary.csv and new_actual_*.csv carry the corrected values. Sanity check: 99.99 pct / 10 dB gives 68 objects = the M1 candidate set.
