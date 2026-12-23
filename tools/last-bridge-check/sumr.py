import re,collections
C=collections.OrderedDict(); cur=''
for l in open('/tmp/brc.txt'):
    if l.startswith('x_'): p=l.split(); cur=' '.join(p[:3])+' '+(p[-2] if p[-2] in('minivan','snowplow') else ''); full=l.strip()
    elif l.startswith('     '):
        k=(cur,re.sub(r'\b(walt|mara|dale|irene|toby)\b','P',re.sub(r'-?[\d.]+(?= cm|,|s | deck|\)|$)','#',l.strip())))
        k=(k[0],re.sub(r'(shot \S+).*',r'\1',k[1]))
        C.setdefault(k,[0,l.strip(),full]); C[k][0]+=1
for k,(n,l,f) in C.items(): print(n,k[0],'|',l,'|',f[len(k[0])-8:][:70])
