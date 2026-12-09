import sys, shutil
sys.path.insert(0, r"C:/Users/benny/OneDrive/Documents/Github/sentinel1-ship-detection/tools")
from osgeo import ogr
ogr.UseExceptions()
import history
scene = "S1D_IW_GRDH_1SDV_20261107T113320_20261107T113345_005361_00A381_864C_COG"
shutil.copy("history_points.gpkg", "h_copy.gpkg")
n = history.add("h_copy.gpkg", scene, "targets.gpkg")
rows = history.read("h_copy.gpkg")
print("added", n, "-> scenes", len(history.scenes(rows)), "rows", len(rows))
try:
    history.add("h_copy.gpkg", scene, "targets.gpkg")
except SystemExit as e:
    print("second add refused:", e)
print("rows after refused add", len(history.read("h_copy.gpkg")))
# zero-point scene: make an empty targets layer
ds = ogr.Open("targets.gpkg"); src = ds.GetLayerByName("targets")
drv = ogr.GetDriverByName("GPKG")
out = drv.CreateDataSource("empty_targets.gpkg")
lay = out.CreateLayer("targets", src.GetSpatialRef(), ogr.wkbPoint)
d = src.GetLayerDefn()
for i in range(d.GetFieldCount()): lay.CreateField(d.GetFieldDefn(i))
del out, ds
history.add("h_copy.gpkg", "ZERO_POINT_SCENE_COG", "empty_targets.gpkg")
rows = history.read("h_copy.gpkg")
print("after adding a scene with 0 points: 'ZERO_POINT_SCENE_COG' in scenes():", "ZERO_POINT_SCENE_COG" in history.scenes(rows))
try:
    history.add("h_copy.gpkg", "ZERO_POINT_SCENE_COG", "empty_targets.gpkg"); print("adding the zero-point scene again: accepted (not refused)")
except SystemExit as e:
    print("refused", e)
# new history file from scratch
import os
if os.path.exists("h_new.gpkg"): os.remove("h_new.gpkg")
history.add("h_new.gpkg", scene, "targets.gpkg"); print("new file rows", len(history.read("h_new.gpkg")))
