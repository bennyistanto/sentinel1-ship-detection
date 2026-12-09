#!/bin/bash
E=/c/Users/benny/miniforge3/envs/climate
export PATH="$E/Library/bin:$E:$PATH"
export MSYS2_ARG_CONV_EXCL='*'
PY="$E/python.exe"
R="C:/Users/benny/OneDrive/Documents/Github/sentinel1-ship-detection"
O="C:/TEMP/claude/s/478285046627/scratchpad/audit_C/rerun"
mkdir -p "$O"
for Z in /h/temp/s1-data/m2/S1D_*.zip; do
  Zm=$(cygpath -m "$Z"); ID=$(basename "$Z" .zip); D=$(echo "$ID" | cut -c18-25)
  M="H:/temp/s1-data/m2/$D"
  "$PY" "$R/tools/label_tiles.py" "$M/utm_sigma0_VV.tif" "$M/utm_sigma0_VH.tif" "$M/distance.tif" --scene-id "$ID" --repeat 10 --out "$O/tiles_$D"
  "$PY" "$R/tools/label_anchor.py" "$R/checks/M2_labels/$D/marks.csv" "$R/checks/M2_labels/$D/tiles.csv" "$M/utm_sigma0_VV.tif" "$M/utm_sigma0_VH.tif" --out "$O/anchored1_$D.csv" > /dev/null
  "$PY" "$R/tools/label_anchor.py" "$R/checks/M2_labels2/$D/marks.csv" "$R/checks/M2_labels/$D/tiles.csv" "$M/utm_sigma0_VV.tif" "$M/utm_sigma0_VH.tif" --out "$O/anchored2_$D.csv" > /dev/null
  "$PY" "$R/tools/label_final.py" "$R/checks/M2_labels/$D/anchored.csv" "$R/checks/M2_labels/$D/review.csv" "$R/checks/M2_labels/$D/tiles.csv" --out "$O/final1_$D.csv"
  "$PY" "$R/tools/label_final.py" "$R/checks/M2_labels2/$D/anchored.csv" "$R/checks/M2_labels2/$D/review.csv" "$R/checks/M2_labels/$D/tiles.csv" --out "$O/final2_$D.csv"
done
"$PY" "$R/tools/label_crops.py" --scenes 20260704 20261113 20261119 20261125 20261201 --dir "H:/temp/s1-data/m2/{scene}" --out "$O/crops"
echo DONE
