"""Picture sheet at given UTM x,y: VV | VH (denoised, dB) zoomed. args: out.png half scale csvfile(with x,y[,tag])"""
import sys, csv, numpy as np
from osgeo import gdal
from PIL import Image, ImageDraw
gdal.UseExceptions()
D='H:/temp/s1-data/m1-rerun/'
out,half,scale,src=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
ncol=int(sys.argv[5]) if len(sys.argv)>5 else 4
vv=gdal.Open(D+'utm_sigma0_VV.tif'); vh=gdal.Open(D+'utm_sigma0_VH.tif')
gt=vv.GetGeoTransform(); W,H=vv.RasterXSize,vv.RasterYSize
def win(ds,c,r):
    a=np.full((2*half,2*half),np.nan,np.float32)
    c0,r0=max(c-half,0),max(r-half,0); c1,r1=min(c+half,W),min(r+half,H)
    a[r0-(r-half):r1-(r-half), c0-(c-half):c1-(c-half)]=ds.GetRasterBand(1).ReadAsArray(c0,r0,c1-c0,r1-r0); return a
def st(a,lo,hi):
    d=10*np.log10(np.clip(a,1e-6,None)); d=np.nan_to_num(d,nan=lo)
    return (np.clip((d-lo)/(hi-lo),0,1)*255).astype(np.uint8)
tiles=[]
for k,r in enumerate(csv.DictReader(open(src))):
    col=int((float(r['x'])-gt[0])/gt[1]); row=int((float(r['y'])-gt[3])/gt[5])
    im=np.hstack([st(win(vv,col,row),-25,0),np.full((2*half,2),255,np.uint8),st(win(vh,col,row),-32,-8)])
    im=Image.fromarray(im).resize((im.shape[1]*scale,im.shape[0]*scale),Image.NEAREST).convert('RGB')
    ImageDraw.Draw(im).text((3,3),r.get('tag',str(k+1)),fill=(255,255,0)); tiles.append(im)
w,h=tiles[0].size; rows=(len(tiles)+ncol-1)//ncol
sheet=Image.new('RGB',(ncol*(w+6),rows*(h+6)),(80,0,0))
for k,t in enumerate(tiles): sheet.paste(t,((k%ncol)*(w+6),(k//ncol)*(h+6)))
sheet.save(out); print(out,sheet.size,len(tiles))
