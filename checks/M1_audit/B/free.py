import sys, csv, numpy as np
from osgeo import gdal, ogr
gdal.UseExceptions()
R='C:/Users/benny/OneDrive/Documents/Github/sentinel1-ship-detection/'
sys.path.insert(0,R+'tools'); from points import objects
D='H:/temp/s1-data/m1-rerun/'
outline=gdal.Open(R+'checks/labels_S1D_20261207.tif').ReadAsArray()
targets=gdal.Open(D+'targets.tif').ReadAsArray()==1
z=gdal.Open(D+'score.tif').ReadAsArray(); lab,n=objects(targets,z,10,10); del z
on=set(np.unique(lab[outline>0]))-{0}
DS=ogr.Open(D+'targets.gpkg'); L=DS.GetLayer()
w=csv.writer(open('free_points.csv','w',newline='')); w.writerow(['x','y','tag','fid','pixels','length_m','width_m','peak_vv_db','peak_vh_db','max_z','lon','lat'])
k=0
for f in L:
    r=int((f['y']-331830)/-10); c=int((f['x']-638910)/10)
    if lab[r,c] not in on:
        k+=1; w.writerow([f['x'],f['y'],str(k),f.GetFID(),f['pixels'],f['length_m'],f['width_m'],f['peak_vv_db'],f['peak_vh_db'],f['max_z'],f['lon'],f['lat']])
print(k)
