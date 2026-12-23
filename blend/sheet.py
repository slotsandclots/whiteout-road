import sys
from PIL import Image
a=[Image.open('/root/vehicle-work/%s.jpg'%v) for v in sys.argv[2:]];w,h=a[0].size;n=(len(a)+1)//2
s=Image.new('RGB',(2*w,n*h))
for i,x in enumerate(a): s.paste(x,((i%2)*w,i//2*h))
s.save('/root/vehicle-work/%s.jpg'%sys.argv[1])
