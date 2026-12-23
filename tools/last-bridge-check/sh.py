import sys; from PIL import Image
I=[Image.open(f'/tmp/mo/o/g_{n}.png') for n in sys.argv[2:]]; w=max(i.width for i in I); c=2
rows=[I[k:k+c] for k in range(0,len(I),c)]; H=sum(max(i.height for i in r)+6 for r in rows)
S=Image.new('RGB',(w*c+6,H),'red'); y=0
for r in rows:
    for k,i in enumerate(r): S.paste(i,(k*(w+6),y))
    y+=max(i.height for i in r)+6
S.save(sys.argv[1]); print(S.size)
