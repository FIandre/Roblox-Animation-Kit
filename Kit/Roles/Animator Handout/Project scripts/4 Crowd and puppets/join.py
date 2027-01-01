# join.py : preview film from the rendered stretches.  python join.py FFMPEG PARTS_FOLDER OUT
import subprocess,sys
ff,p,out=sys.argv[1:4];A='../../Introduction/'
# (file, first film picture of the file, first and last film picture used)
L=[(p+'/a.mp4',0,0,390),(p+'/f391-404.mp4',391,391,404),(A+'Demon King clip.mp4',405,405,588),(p+'/f589-601.mp4',589,589,601),(p+'/b.mp4',589,602,945),(p+'/f946-992.mp4',946,946,992),(p+'/b.mp4',589,993,1039),(p+'/f1040-1058.mp4',1040,1040,1058),(p+'/1059-1158.mp4',1059,1059,1158),(p+'/1159-1258.mp4',1159,1159,1258),(p+'/1259-1359.mp4',1259,1259,1351),(p+'/c.mp4',1059,1352,1576),(p+'/f1577-1589.mp4',1577,1577,1589)]
assert [a for *_,a,b in L]==[0]+[b+1 for *_,b in L[:-1]] and L[-1][3]==1589
c=[ff,'-v','error','-y'];g=''
for i,(f,o,a,b) in enumerate(L):
 c+=['-i',f];g+=f'[{i}:v]trim=start_frame={a-o}:end_frame={b-o+1},setpts=PTS-STARTPTS,scale=720:1280:flags=lanczos,setsar=1,fps=30,format=yuv420p[v{i}];'
n=len(L);c+=['-i',A+'Voice/Narration, both parts (13.5% faster).mp3']
g+=''.join(f'[v{i}]' for i in range(n))+f'concat=n={n}:v=1:a=0[v];[{n}:a]volume=12dB,apad=whole_dur=53[s]'
subprocess.run(c+['-filter_complex',g,'-map','[v]','-map','[s]','-t','53','-c:v','libx264','-preset','slow','-crf','20','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart',out],check=True)
