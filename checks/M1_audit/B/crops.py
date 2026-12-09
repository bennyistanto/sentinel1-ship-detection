import sys, csv, numpy as np
from osgeo import gdal
from PIL import Image, ImageDraw
D='H:/temp/s1-data/m1-rerun/'
vv=gdal.Open(D+'utm_sigma0_VV.tif'); vh=gdal.Open(D+'utm_sigma0_VH.tif')
gt=vv.GetGeoTransform(); W,H=vv.RasterXSize,vv.RasterYSize
cands={int(r['id']):r for r in csv.DictReader(open('H:/temp/s1-data/m1/labels/candidates.csv'))}
ids=[int(s) for s in sys.argv[2].split(',')]; half=int(sys.argv[3]); scale=int(sys.argv[4]); out=sys.argv[1]
def win(ds,c,r):
    c0,r0=max(c-half,0),max(r-half,0); c1,r1=min(c+half,W),min(r+half,H)
    a=np.full((2*half,2*half),np.nan,np.float32)
    a[r0-(r-half):r1-(r-half), c0-(c-half):c1-(c-half)]=ds.GetRasterBand(1).ReadAsArray(c0,r0,c1-c0,r1-r0)
    return a
def st(a,lo,hi):
    d=10*np.log10(np.clip(a,1e-6,None)); d=np.nan_to_num(d,nan=lo)
    return (np.clip((d-lo)/(hi-lo),0,1)*255).astype(np.uint8)
tiles=[]
for i in ids:
    c=cands[i]; col=int((float(c['x'])-gt[0])/gt[1]); row=int((float(c['y'])-gt[3])/gt[5])
    a=st(win(vv,col,row),-25,0); b=st(win(vh,col,row),-32,-8)
    im=np.hstack([a,np.full((2*half,2),255,np.uint8),b])
    im=Image.fromarray(im).resize((im.shape[1]*scale,im.shape[0]*scale),Image.NEAREST).convert('RGB')
    ImageDraw.Draw(im).text((3,3),str(i),fill=(255,255,0)); tiles.append(im)
n=4; w,h=tiles[0].size; rows=(len(tiles)+n-1)//n
sheet=Image.new('RGB',(n*(w+6),rows*(h+6)),(80,0,0))
for k,t in enumerate(tiles): sheet.paste(t,((k%n)*(w+6),(k//n)*(h+6)))
sheet.save(out); print(sheet.size)
