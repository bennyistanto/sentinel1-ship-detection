"""Test run.covers() on synthetic outlines (imports the function only; main() is not called)."""
import sys
sys.path.insert(0, r"C:/Users/benny/OneDrive/Documents/Github/sentinel1-ship-detection/tools")
import run
def poly(w, s, e, n): return {"type": "Polygon", "coordinates": [[[w, s], [e, s], [e, n], [w, n], [w, s]]]}
print("BOX", run.BOX)
print("outline larger than box:", run.covers({"geometry": poly(99, 1, 102, 4)}))
print("outline = box exactly:", run.covers({"geometry": poly(*run.BOX)}))
print("outline missing 0.01 deg in the north:", run.covers({"geometry": poly(99, 1, 102, 2.99)}))
mp = {"type": "MultiPolygon", "coordinates": [poly(99, 1, 102, 2.7)["coordinates"], poly(99, 2.7, 102, 4)["coordinates"]]}
print("multipolygon of two touching halves:", run.covers({"geometry": mp}))
