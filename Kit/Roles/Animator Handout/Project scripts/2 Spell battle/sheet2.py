import glob,re,sys
from PIL import Image,ImageDraw
suf,out,cols,W=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4])
fs=sorted(glob.glob(f'Checks/SP2-{suf}-*.png'),key=lambda f:int(re.findall(r'(\d+)\.png',f)[0]))
if len(sys.argv)>5:
    k=set(sys.argv[5].split(','));fs=[f for f in fs if str(int(re.findall(r'(\d+)\.png',f)[0])) in k]
H=round(W*16/9);im=Image.new('RGB',(W*cols,H*-(-len(fs)//cols)))
for i,f in enumerate(fs):
    a=Image.open(f).convert('RGB').resize((W,H),Image.LANCZOS);ImageDraw.Draw(a).text((4,4),re.findall(r'(\d+)\.png',f)[0],fill=(255,0,255));im.paste(a,((i%cols)*W,(i//cols)*H))
im.save(out,quality=88);print(len(fs),im.size)
