#!/usr/bin/env python3
"""Runs a fight from Fights/NAME.py.

  python run.py setup                       finds Blender, ffmpeg, browser and Python packages
  python run.py check  NAME                 paths, camera and checks in seconds, saves nothing
  python run.py make   NAME v01             full motion, ground contact, staff, checks, saves Output/NAME-v01.blend
  python run.py stills NAME 0,60,120        sheet of still pictures in Checks/   (add 16x9 for the wide picture)
  python run.py poses  NAME 60,120          enlarged crops of both bodies in Checks/
  python run.py video  NAME v01             silent, unlit video in Output/       (add 16x9 for the wide picture)
"""
import sys,os,re,json,shutil,subprocess,importlib.util
from pathlib import Path
home=Path(__file__).resolve().parent;eng=home/'Engine';work=home/'Work'
for d in ('Work','Checks','Output'):(home/d).mkdir(exist_ok=True)
try:conf=json.loads((home/'settings.json').read_text(encoding='utf8'))
except json.JSONDecodeError:sys.exit('settings.json cannot be read. Write paths with / instead of \\, and check commas and quotes.')
pw=importlib.util.find_spec('playwright')                      # the Python package brings a complete Playwright for Node along
if pw and pw.origin:os.environ.setdefault('FIGHT_PLAYWRIGHT',str(Path(pw.origin).parent/'driver'/'package'))

def tool(name):
    for c in [conf.get(name)]+conf.get(name+'_try',[]):
        if c and '*' in c:
            c=Path(c).expanduser();l=sorted(Path(c.anchor).glob(str(c.relative_to(c.anchor))),key=lambda p:[int(x) for x in ''.join(k if k.isdigit() else ' ' for k in p.parent.name).split()]);c=l[-1] if l else None
        if c and Path(c).expanduser().exists():return str(Path(c).expanduser())
    if shutil.which(name):return shutil.which(name)
    if name=='ffmpeg' and importlib.util.find_spec('imageio_ffmpeg'):import imageio_ffmpeg;return imageio_ffmpeg.get_ffmpeg_exe()
    return None
def need(name):
    t=tool(name)
    if not t:sys.exit(f'{name} not found. Enter its full path in settings.json, then run: python run.py setup')
    return t
def call(cmd,quiet=False):
    p=subprocess.run(cmd,cwd=eng,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding='utf8',errors='replace')
    lines=[l for l in p.stdout.splitlines() if l.strip() and not l.startswith(('Blender 5','Blender quit','INFO','Info')) and 'Warning' not in l and '| INFO: ' not in l]
    bad=p.returncode!=0 or any(l.startswith(('Traceback','Error: Python')) for l in lines)
    if not quiet or bad:print('\n'.join(lines),flush=True)
    if bad:sys.exit('STOPPED: '+Path(cmd[0]).name+' failed, see the lines above')
def blender(script,*a,quiet=False):call([need('blender'),'-b','--factory-startup','--python-exit-code','1','--python',str(eng/script),'--',str(eng),*map(str,a)],quiet)
def plan(name):
    f=home/'Fights'/(name+'.py')
    if not name.isidentifier():sys.exit(f'"{name}" cannot be used as a name. Use letters, digits and _, no spaces, no digit at the start, and rename the file in Fights/.')
    if not f.exists():sys.exit('No fight '+name+'. There are: '+', '.join(p.stem for p in (home/'Fights').glob('*.py')))
    l=re.findall(r'''^SET\s*=\s*(['"])(.+?)\1''',f.read_text(encoding='utf8'),re.M)
    if not l:sys.exit(f"Fights/{f.name} has no line SET='your set.blend'")
    s=home/'Set'/l[-1][1]
    if not s.exists():sys.exit('Set not found: Set/'+s.name)
    o=work/(s.stem+'-solid.npz')
    if not o.exists() or o.stat().st_mtime<s.stat().st_mtime:blender('set.py',s)
    return f
def baked(name):
    f=plan(name);c=work/(name+'-cam.json')
    if not c.exists():sys.exit('Run first: python run.py make '+name+' v01')
    if f.stat().st_mtime>c.stat().st_mtime:print('NOTE: Fights/'+f.name+' is newer than the motion. Run "make" again to see the changes.')
def sheet(name,label,nums,cols=4,width=420):
    from PIL import Image,ImageDraw
    ims=[]
    for n in nums:
        p=home/'Checks'/f'{name}-{label}-{n:03d}.png';im=Image.open(p).convert('RGB');im=im.resize((width,round(im.height*width/im.width)),3);ImageDraw.Draw(im).text((8,6),str(n),fill='yellow');ims.append(im);p.unlink()
    cols=min(cols,len(ims));w,h=ims[0].size;s=Image.new('RGB',(cols*(w+4),-(-len(ims)//cols)*(h+4)))
    for i,im in enumerate(ims):s.paste(im,(i%cols*(w+4),i//cols*(h+4)))
    o=home/'Checks'/f'{name}-{label}.jpg';s.save(o,quality=90);print('PICTURE Checks/'+o.name)
def shoot(name,fmt,height,nums,label):call(['node','record.cjs',name,'stills',fmt,str(height),','.join(map(str,nums)),label])
def numbers(name,text):
    n=len(json.loads((work/(name+'.json')).read_text())['frames']);l=[int(x) for x in text.split(',')];return sorted({x+n if x<0 else x for x in l})
def setup():
    ok=True;print('Python',sys.version.split()[0])
    miss=[p for p,m in (('numpy','numpy'),('scipy','scipy'),('pillow','PIL')) if not importlib.util.find_spec(m)]
    if miss:ok=False;print('MISSING Python packages:  python -m pip install',*miss)
    for n in ('blender','ffmpeg','node'):
        t=tool(n)
        if not t:ok=False;print('MISSING',n,{'blender':'- install Blender 5.3 or enter the path in settings.json','ffmpeg':'- python -m pip install imageio-ffmpeg, or enter the path in settings.json','node':'- install Node.js 20 or newer'}[n]);continue
        v=subprocess.run([t,'-version' if n=='ffmpeg' else '--version'],capture_output=True,text=True).stdout.splitlines()[0];print('found',v.split(' Copyright')[0][:60],'·',t)
        if n=='blender' and tuple(int(x) for x in v.split()[1].split('.')[:2])<(5,3):ok=False;print('  too old: the character file needs Blender 5.3 or newer')
    if tool('node') and subprocess.run(['node','browser.cjs'],cwd=eng).returncode:ok=False
    print('READY' if ok else 'NOT READY')
    if not ok:sys.exit(1)
def main():
    a=[x for x in sys.argv[1:] if x not in('9x16','16x9')];fmt='16x9' if '16x9' in sys.argv else '9x16'
    if not a or a[0] not in('setup','check','make','stills','poses','video') or (a[0]!='setup' and len(a)<2):sys.exit(__doc__)
    if a[0]=='setup':return setup()
    name=a[1]
    if a[0]=='check':plan(name);return blender('fight.py',name,'x','--dry')
    if a[0]=='make':
        tag=a[2] if len(a)>2 else 'v01';plan(name)
        if (home/'Output'/f'{name}-{tag}.blend').exists() and '--again' not in a:sys.exit(f'Output/{name}-{tag}.blend exists. Use the next version, or add --again to replace it.')
        for s in ('lift','staff'):(work/f'{name}-{s}.json').unlink(missing_ok=True)
        blender('fight.py',name,tag,'--first',quiet=True);call([sys.executable,'staff.py',name])
        blender('fight.py',name,tag,'--save');return call([sys.executable,'touch.py',name])
    baked(name)
    if a[0]=='video':
        tag=a[2] if len(a)>2 else 'v01';o=home/'Output'/f'{name}-{tag}-{fmt}.mp4'
        if o.exists() and '--again' not in a:sys.exit(f'Output/{o.name} exists. Use the next version, or add --again to replace it.')
        call(['node','record.cjs',name,'video',fmt,str(1920 if fmt=='9x16' else 1080),'0','v',need('ffmpeg'),str(o)]);return print('VIDEO Output/'+o.name)
    n=numbers(name,a[2] if len(a)>2 else '0,-1')
    if a[0]=='stills':shoot(name,fmt,960 if fmt=='9x16' else 540,n,'stills-'+fmt);return sheet(name,'stills-'+fmt,n,6 if fmt=='9x16' else 3,320 if fmt=='9x16' else 640)
    shoot(name,fmt,1920 if fmt=='9x16' else 1080,n,'poses');call([sys.executable,'poses.py',name,fmt,','.join(map(str,n))])
if __name__=='__main__':main()
