import sys,re
# unique findings per scene, party sizes folded
cur=None;D={}
for l in open(sys.argv[1]):
    if l[0]!=' ': cur=l.strip().rsplit(' ',1); continue
    if cur is None: continue
    D.setdefault(cur[0],{}).setdefault(l.strip(),[]).append(cur[1][2:])
for k,v in D.items():
    print(k); [print('   ',x,'['+''.join(sorted(set(n)))+']') for x,n in v.items()]
