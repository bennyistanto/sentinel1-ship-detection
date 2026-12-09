"""Which gaps does points.objects(join_px=10) actually join? Two single pixels at offset (dr, dc)."""
import numpy as np
from scipy import ndimage
J = 10
res = {}
for dr in range(0, 20):
    for dc in range(0, 20):
        a = np.zeros((60, 60), bool); a[20, 20] = True; a[20 + dr, 20 + dc] = True
        if dr == dc == 0: continue
        d = ndimage.binary_dilation(a, iterations=(J + 1) // 2)
        lab, n = ndimage.label(d, structure=np.ones((3, 3)))
        res[(dr, dc)] = n == 1
along = max(dc for (dr, dc), v in res.items() if dr == 0 and v)
diag = max(dr for (dr, dc), v in res.items() if dr == dc and v)
print(f"join 100 m (10 px): joined along a row up to {along} px apart ({along*10} m centre to centre);"
      f" on the diagonal up to ({diag},{diag}) = {np.hypot(diag,diag)*10:.0f} m")
eu = [np.hypot(*k) * 10 for k, v in res.items() if v]; no = [np.hypot(*k) * 10 for k, v in res.items() if not v]
print(f"largest Euclidean distance joined {max(eu):.0f} m; smallest not joined {min(no):.0f} m")
