import sys,glob
from PIL import Image,ImageDraw,ImageFont
d,out=sys.argv[1:3];fs=sorted(glob.glob(d+'/*.png'));im=[Image.open(f) for f in fs];w,h=im[0].size
cols=5;rows=(len(im)+cols-1)//cols;g=40;lab=70
f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',34)
S=Image.new('RGB',(cols*(w+g)+g,rows*(h+g+lab)+g),'#f3f1ec');dr=ImageDraw.Draw(S)
for i,(a,fn) in enumerate(zip(im,fs)):
    x=g+(i%cols)*(w+g);y=g+(i//cols)*(h+g+lab);dr.text((x,y),fn.split('/')[-1][:-4],fill='#222',font=f);S.paste(a,(x,y+lab))
S.save(out);print(S.size)
