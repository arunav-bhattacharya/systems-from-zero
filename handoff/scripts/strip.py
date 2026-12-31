import subprocess,sys,os,re
F='web/video/film/txn-07.mp4'; D=os.environ['TMPDIR']+'/st'; os.makedirs(D,exist_ok=True); [os.remove(D+'/'+f) for f in os.listdir(D)]
T=sys.argv[1:]
def s(t): m,x=t.split(':'); return int(m)*60+float(x)
for i,t in enumerate(T):
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(max(0,s(t)-.12)),'-i',F,'-frames:v','1','-t','1.2','-vf',"select='not(mod(n,4))',setpts=N/30/TB,scale=460:-1,tile=7x1:padding=4",'-fps_mode','vfr',f'{D}/{i:02d}.jpg'],check=True)
subprocess.run(['ffmpeg','-v','error','-y','-i',f'{D}/%02d.jpg','-vf',f'tile=1x{len(T)}:padding=6:color=red','-frames:v','1',f'{D}/all.jpg'],check=True)
