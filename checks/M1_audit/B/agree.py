import csv
from collections import Counter
E={int(r['id']):r for r in csv.DictReader(open('C:/Users/benny/OneDrive/Documents/Github/sentinel1-ship-detection/checks/labels_S1D_20261207.csv'))}
B={int(r['id']):r['label'] for r in csv.DictReader(open('blind_labels.csv'))}
cats=['ship','small','clutter','unsure']
def kappa(pairs, cats):
    n=len(pairs); c=Counter(pairs)
    po=sum(c[(k,k)] for k in cats)/n
    a=Counter(p[0] for p in pairs); b=Counter(p[1] for p in pairs)
    pe=sum(a[k]*b[k] for k in cats)/n/n
    return po,pe,(po-pe)/(1-pe)
pairs=[(E[i]['label'],B[i]) for i in range(1,69)]
c=Counter(pairs)
print('rows=existing, cols=blind')
print('%8s'%'',*['%8s'%k for k in cats],'   total')
for a in cats[:3]:
    print('%8s'%a,*['%8d'%c[(a,b)] for b in cats],'%8d'%sum(c[(a,b)] for b in cats))
print('%8s'%'total',*['%8d'%sum(c[(a,b)] for a in cats) for b in cats])
print('row-level po,pe,kappa (unsure as own category): %.3f %.3f %.3f'%kappa(pairs,cats))
# unsure excluded
p2=[p for p in pairs if p[1]!='unsure']
print('excluding blind-unsure n=%d: %.3f %.3f %.3f'%(len(p2),*kappa(p2,cats)))
# vessel vs clutter (ship+small = vessel)
m=lambda l:{'ship':'vessel','small':'vessel'}.get(l,l)
p3=[(m(a),m(b)) for a,b in pairs]
print('vessel/clutter/unsure: %.3f %.3f %.3f'%kappa(p3,['vessel','clutter','unsure']))
print('disagreements:')
for i in range(1,69):
    if E[i]['label']!=B[i]: print(i,E[i]['label'],'->',B[i],'| obj',E[i]['object'],'| px',E[i]['pixels'],E[i]['peak_vv_db'],E[i]['peak_vh_db'])
