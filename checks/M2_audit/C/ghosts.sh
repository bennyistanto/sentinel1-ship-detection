#!/bin/bash
E=/c/Users/benny/miniforge3/envs/climate
export PATH="$E/Library/bin:$E:$PATH"
export MSYS2_ARG_CONV_EXCL='*'
PY="$E/python.exe"; R="C:/Users/benny/OneDrive/Documents/Github/sentinel1-ship-detection"; O="C:/TEMP/claude/s/478285046627/scratchpad/audit_C/ghosts"; mkdir -p $O
for Z in /h/temp/s1-data/m2/S1D_*.zip; do
  Zm=$(cygpath -m "$Z"); D=$(basename "$Z" | cut -c18-25); M="H:/temp/s1-data/m2/$D"
  echo "=== $D"
  "$PY" "$R/tools/points.py" "$M/targets.tif" "$M/score.tif" "$M/utm_sigma0_VV.tif" "$M/utm_sigma0_VH.tif" --scene "$Zm" --keep-ghosts --out "$O/kg_$D.gpkg"
  "$PY" "$R/tools/points.py" "$M/targets.tif" "$M/score.tif" "$M/utm_sigma0_VV.tif" "$M/utm_sigma0_VH.tif" --scene "$Zm" --out "$O/frozen_$D.gpkg" | tail -2
done
