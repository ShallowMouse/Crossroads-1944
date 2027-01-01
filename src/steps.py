"""Footsteps in service boots, from Kenney's Impact Sounds (CC0). Writes fps/a/steps.bin: five steps each on stone, earth, grass and boards."""
import sys,glob,subprocess,numpy as np,json,struct
from scipy.signal import butter,sosfilt
D=sys.argv[1];R=24000;rng=np.random.default_rng(4)
def ld(n):return np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-i',glob.glob(D+'/**/'+n+'.ogg',recursive=True)[0],'-ac','1','-ar',str(R),'-f','s16le','-'],capture_output=True).stdout,'i2')/32768
lp=lambda x,f:sosfilt(butter(2,f,'low',fs=R,output='sos'),x)
hp=lambda x,f:sosfilt(butter(2,f,'high',fs=R,output='sos'),x)
def fit(x,T):n=int(T*R);y=np.zeros(n);x=x[:n];y[:len(x)]=x;k=int(.35*n);y[-k:]*=np.linspace(1,0,k)**2;return y
def at(x,t,T):return fit(np.r_[np.zeros(int(t*R)),x],T)
out={}
for i in range(5):
    c,g,w,s=ld(f'footstep_concrete_00{i}'),ld(f'footstep_grass_00{i}'),ld(f'footstep_wood_00{i}'),ld(f'footstep_snow_00{i}');c2=ld(f'footstep_concrete_00{(i+2)%5}');d=.055+.02*rng.random()
    # heel, then the sole coming down after it, with a little grit
    out[f'stone{i}']=.55*at(lp(c,2600),0,.26)+.30*at(lp(c2,1900),d,.26)+.10*fit(hp(lp(s,5200),900),.26)
    out[f'earth{i}']=.50*at(lp(c,620),0,.28)+.22*at(lp(c2,520),d,.28)+.17*fit(lp(s,2300),.28)
    out[f'grass{i}']=.42*at(lp(c,420),0,.34)+.20*fit(lp(g,1900),.34)
    out[f'board{i}']=.62*fit(lp(w,1500),.28)+.22*at(lp(c,1500),d,.28)
buf=b'';H={}
for k,x in out.items():
    x=hp(x,45);x/=np.sqrt((x**2).mean())+1e-9;x*=.11;x=np.tanh(x*1.2)/1.2;H[k]=[len(buf)//2,len(x)];buf+=(np.clip(x,-1,1)*32767).astype('<i2').tobytes()
h=json.dumps({'r':R,'s':H}).encode();h+=b' '*((-len(h)-4)%4);open('/home/claude/fps/a/steps.bin','wb').write(struct.pack('<I',len(h))+h+buf);print(len(buf),{k:round(float(np.abs(np.frombuffer(buf,'<i2')[a:a+n]).max()/32768),2) for k,(a,n) in H.items()})
