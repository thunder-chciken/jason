import sys,glob,os
from PIL import Image,ImageDraw
d,out,cols=sys.argv[1],sys.argv[2],int(sys.argv[3]); n=sys.argv[4:] or [os.path.basename(f)[:-4] for f in sorted(glob.glob(d+"/*.png"))]
W,H=800,500; s=Image.new("RGB",(W*cols,H*-(-len(n)//cols)))
for i,k in enumerate(n):
    im=Image.open(f"{d}/{k}.png").convert("RGB").resize((W,H)); ImageDraw.Draw(im).text((8,6),k,fill="red"); s.paste(im,(i%cols*W,i//cols*H))
s.save(out,quality=88)
