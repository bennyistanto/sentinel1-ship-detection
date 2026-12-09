"""Point crops called non-target by both labellers, sorted by note keywords (labeller 2 notes), per scene."""
import csv, re
from collections import Counter, defaultdict
R = "C:/Users/benny/OneDrive/Documents/Github/sentinel1-ship-detection/checks/M2_crops/"
k = {r['crop']: r for r in csv.DictReader(open(R + 'key.csv'))}
a = {r['crop']: r for r in csv.DictReader(open(R + 'marks_standin.csv', encoding='utf-8'))}
b = {r['crop']: r for r in csv.DictReader(open(R + 'marks_labeller2.csv', encoding='utf-8'))}
def kind(note):
    n = note.lower()
    if re.search(r"line|band|filament", n): return "line/band/filament"
    if re.search(r"several|parallel|ghost", n): return "multiple or ghost streaks"
    if re.search(r"diffuse|ring|large|elongated blob", n): return "diffuse, ring or large blob"
    return "faint small spot or streak"
tab = defaultdict(Counter)
for c, r in k.items():
    if r['kind'] == 'point' and a[c]['class'] != 'target' and b[c]['class'] != 'target':
        tab[kind(b[c]['note'] + ' ' + a[c]['note'])][r['scene']] += 1
for t, cnt in tab.items():
    print(f"{t:30s} total {sum(cnt.values()):3d}  " + "  ".join(f"{s} {cnt[s]}" for s in sorted({x['scene'] for x in k.values()})))
# per scene: points, non-target by both
sc = Counter(r['scene'] for r in k.values() if r['kind'] == 'point')
print({s: sc[s] for s in sorted(sc)})
