"""Every clip must start and end in silence and sit at about the same loudness."""
import subprocess,glob,os,sys,numpy as np
from concurrent.futures import ThreadPoolExecutor
def rd(f): return f,np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','48000','-f','f32le','-'],capture_output=True).stdout,np.float32)
bad=[]; V=[]; tot=0
for f,x in ThreadPoolExecutor(4).map(rd,sorted(glob.glob('site/assets/audio/vo/c*.mp3'))):
    h=480; e=np.array([20*np.log10(np.sqrt((x[i:i+h]**2).mean())+1e-7) for i in range(0,len(x)-h,h)]); sp=np.flatnonzero(e>-45); v=e[e>np.percentile(e,60)].mean(); V.append(v); tot+=len(x)/48000; r=(os.path.basename(f)[:-4],round(float(e[2:5].mean())),round(float(e[-7:-4].mean())),int(sp[0]*10),int((len(e)-sp[-1])*10),round(float(abs(x).max()),2))
    if r[1]>-42 or r[2]>-42 or r[3]>300 or r[4]>450 or r[5]>.9: bad.append(r)
print(len(V),'clips,',round(tot),'s; voice level',round(min(V),1),round(float(np.median(V)),1),round(max(V),1)); print('id start end lead tail peak:',bad or 'all clean'); sys.exit(bool(bad))
