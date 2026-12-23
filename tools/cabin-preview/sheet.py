import sys,glob
from PIL import Image,ImageDraw
d,out,step,cols=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); fps=float(sys.argv[5]); t0=float(sys.argv[6]) if len(sys.argv)>6 else 0
f=sorted(glob.glob(d+'/*.ppm'))[::step]; w,h=int(1600/cols),int(900/cols)
s=Image.new('RGB',(w*cols,h*((len(f)+cols-1)//cols)))
for i,p in enumerate(f):
    im=Image.open(p).resize((w,h)); ImageDraw.Draw(im).text((4,2),f'{t0+int(p[-9:-4])/fps:.2f}',fill=(255,255,0)); s.paste(im,(i%cols*w,i//cols*h))
s.save(out,quality=88)
