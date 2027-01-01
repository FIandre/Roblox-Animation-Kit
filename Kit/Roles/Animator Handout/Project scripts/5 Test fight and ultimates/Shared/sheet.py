import sys;from PIL import Image,ImageDraw;from pathlib import Path
fs=sys.argv[2].split(',');S=Path('../Work/stills');c=int(sys.argv[3]) if len(sys.argv)>3 else 8;w=int(sys.argv[4]) if len(sys.argv)>4 else 230;h=w*16//9;im=Image.new('RGB',(w*c,h*-(-len(fs)//c)))
for i,f in enumerate(fs):
 a=Image.open(S/(f.zfill(3)+'.jpg')).resize((w,h),Image.LANCZOS);ImageDraw.Draw(a).text((5,4),f,fill=(180,0,0),font_size=18);im.paste(a,(i%c*w,i//c*h))
im.save(sys.argv[1],quality=88)
