#!/bin/bash
E=/c/Users/benny/miniforge3/envs/climate
export PATH="$E/Library/bin:$E:$PATH"; export MSYS2_ARG_CONV_EXCL='*'
PY="$E/python.exe"; R="C:/Users/benny/OneDrive/Documents/Github/sentinel1-ship-detection"; O="C:/TEMP/claude/s/478285046627/scratchpad/audit_C/f64"
for Z in /h/temp/s1-data/m2/S1D_*.zip; do
  Zm=$(cygpath -m "$Z"); D=$(basename "$Z" | cut -c18-25); M="H:/temp/s1-data/m2/$D"
  echo "=== $D"
  "$PY" detect64.py "$M/utm_sigma0n_VV.tif" "$M/utm_sigma0n_VH.tif" "$M/distance.tif" --channel vvvh --z 80 --out "$O/targets_$D.tif" --score-out "$O/score_$D.tif"
  "$PY" "$R/tools/points.py" "$O/targets_$D.tif" "$O/score_$D.tif" "$M/utm_sigma0_VV.tif" "$M/utm_sigma0_VH.tif" --scene "$Zm" --out "$O/targets_$D.gpkg" | grep -v "^  ghost"
done
echo DONE
