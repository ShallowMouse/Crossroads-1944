# Two original pieces for the menus. (c) the game's; made with FluidR3 GM (MIT).
import pretty_midi as pm,numpy as np,subprocess,random,sys
from scipy.io import wavfile
from scipy.signal import butter,sosfilt
N={'C':0,'Db':1,'D':2,'Eb':3,'E':4,'F':5,'Gb':6,'G':7,'Ab':8,'A':9,'Bb':10,'B':11}
def p(s):return N[s[:-1]]+12*(int(s[-1])+1)
rg=random.Random(11)
class Band:
    def __init__(s,bpm,swing):s.b=60/bpm;s.sw=swing;s.m=pm.PrettyMIDI(initial_tempo=bpm);s.i={};s.rit=None
    def t(s,x):
        k=int(x);f=x-k;f=(f/.5*s.sw if f<.5 else s.sw+(f-.5)/.5*(1-s.sw)) if s.sw!=.5 else f
        x=k+f
        if s.rit and x>s.rit:x=s.rit+(x-s.rit)+(x-s.rit)**2*.035
        return x*s.b+.4
    def ins(s,n,prog,drum=False,vol=100,pan=64,rev=50):
        q=pm.Instrument(prog,is_drum=drum,name=n);s.i[n]=q;s.m.instruments.append(q)
        for c,v in((7,vol),(10,pan),(91,rev)):q.control_changes.append(pm.ControlChange(c,v,0))
        return q
    def n(s,who,note,at,d,v=80,late=.0,leg=.96):
        a=s.t(at)+late+rg.gauss(0,.008);e=s.t(at+d*leg)+late;s.i[who].notes.append(pm.Note(max(1,min(127,int(v+rg.gauss(0,4)))),note if isinstance(note,int) else p(note),max(0,a),max(a+.06,e)));return a,e
    def vib(s,who,a,e,depth=260,rate=5.2,delay=.35):
        """swell and vibrato on a held note"""
        q=s.i[who];t=a
        while t<e:
            k=max(0,min(1,(t-a-delay)/.4));q.pitch_bends.append(pm.PitchBend(int(depth*k*np.sin(2*np.pi*rate*(t-a))),t));t+=.025
        q.pitch_bends.append(pm.PitchBend(0,e))
    def line(s,who,L,at,v=84,late=.02,vib=True,tr=0):
        for note,d in L:
            if note:
                a,e=s.n(who,p(note)+tr,at,d,v+(4 if d>=2 else 0),late)
                if vib and d>=1.5:s.vib(who,a,e)
            at+=d
        return at
CH={'Eb6':['Eb','G','Bb','C'],'Ebmaj7':['Eb','G','Bb','D'],'Cm7':['C','Eb','G','Bb'],'Fm7':['F','Ab','C','Eb'],'Bb7':['Bb','D','F','Ab'],'Gm7':['G','Bb','D','F'],'C7':['C','E','G','Bb'],'Bbm7':['Bb','Db','F','Ab'],'Eb7':['Eb','G','Bb','Db'],'Abmaj7':['Ab','C','Eb','G'],'Abm6':['Ab','B','Eb','F'],'F9':['F','A','Eb','G'],'Bdim':['B','D','F','Ab']}
def under(mel,ch,n=3):
    """the section: close harmony hung beneath the tune"""
    pc=[N[x] for x in CH[ch]];out=[];q=mel-1
    while len(out)<n:
        if q%12 in pc and (mel-q>1 or len(out)):out.append(q);q-=2
        q-=1
    return out
def forties():
    b=Band(74,.64)
    b.ins('trumpet',59,vol=92,pan=58,rev=60);b.ins('clar',71,vol=88,pan=70,rev=60);b.ins('tenor',66,vol=98,pan=60,rev=60)
    for k,(pr,pn) in enumerate(((65,50),(65,78),(66,44),(66,84))):b.ins('sax%d'%k,pr,vol=66,pan=pn,rev=60)
    for k,pn in enumerate((34,40,46)):b.ins('bone%d'%k,57,vol=62,pan=pn,rev=66)
    b.ins('piano',0,vol=74,pan=80,rev=40);b.ins('bass',32,vol=104,pan=64,rev=18);b.ins('gtr',26,vol=44,pan=90,rev=24);b.ins('dr',40,True,vol=78,rev=30)
    A=[['Ebmaj7'],['Cm7'],['Fm7'],['Bb7'],['Gm7'],['C7'],['Fm7','Bb7'],['Eb6','Bb7']];A3=A[:-1]+[['Eb6']];B=[['Bbm7'],['Eb7'],['Abmaj7'],['Abm6'],['Gm7'],['C7'],['F9'],['Fm7','Bb7']]
    I=[['Ebmaj7'],['Bdim'],['Fm7'],['Bb7']];T=[['Abm6'],['Ebmaj7'],['Fm7','Bb7'],['Eb6'],['Eb6']]
    form=I+A+A+B+A3+T
    mA=[('D5',1.5),('C5',.5),('Bb4',2),('G4',1),('Bb4',1),('C5',2),('Eb5',1.5),('D5',.5),('C5',1),('Ab4',1),('C5',3),('Bb4',1),('D5',1),('F5',1),('D5',2),('C5',1),('D5',1),('E5',2),('F5',1.5),('Eb5',.5),('D5',1),('Ab4',1)]
    a1=mA+[('G4',3),(None,1)];a2=mA+[('Eb5',2.5),(None,.5),('Bb4',.5),('C5',.5)];a3=mA+[('Eb5',4)]
    mB=[('Db5',1),('F5',1),('Ab5',2),('G5',1.5),('F5',.5),('Db5',2),('C5',1),('Eb5',1),('G5',2),('F5',1.5),('Eb5',.5),('B4',2),('Bb4',1),('D5',1),('F5',2),('E5',1.5),('D5',.5),('Bb4',2),('A4',1),('C5',1),('G5',2),('F5',2),('D5',1),('C5',1)]
    total=len(form)*4;b.rit=total-10
    # rhythm: bass in two, soft brushes, piano and guitar on the beat
    for k,c in enumerate(form):
        t=k*4;cs=c if len(c)==2 else [c[0],c[0]];last=k>=len(form)-1
        r=[N[CH[x][0]]+(36 if N[CH[x][0]]<9 else 24) for x in cs];f=[N[CH[x][2]]+(36 if N[CH[x][2]]<5 else 24) for x in cs]
        if last:b.n('bass',r[0],t,4,82)
        else:
            nx=form[k+1][0];ap=N[CH[nx][0]]+(36 if N[CH[nx][0]]<9 else 24)
            b.n('bass',r[0],t,1.7,84);b.n('bass',r[1] if len(c)==2 else f[0],t+2,1.6 if k%4!=3 else .9,78)
            if k%4==3 or k%4==1:b.n('bass',ap+(1 if rg.random()<.5 else -1),t+3,.9,66)
        for q in range(4):
            ch=cs[q//2];v=[N[x]+48+(12 if N[x]<3 else 0) for x in CH[ch]]
            if not last or q==0:
                for x in v[1:]:b.n('gtr',x,t+q,.42,46+(8 if q%2 else 0),late=.006*x%.02)
            b.n('dr',38 if q%2 else 40,t+q,.3,30+(10 if q%2 else 0)) if k>1 and not last else None
        if k>1 and not last:
            for q in(0,1,1.5,2,3,3.5):b.n('dr',51,t+q,.2,34 if q in(1,3) else 24)
        if not last:
            for q,l in((.5,.8),(2.5,1)) if k%2 else ((1,1.4),(3.5,.5)):
                ch=cs[int(q)//2];[b.n('piano',N[x]+60,t+q,l,44+rg.randint(-4,6),late=.004*i) for i,x in enumerate(CH[ch])]
        elif last:[b.n('piano',N[x]+60+o,t+.0,4,52,late=.05*i) for i,(x,o) in enumerate(zip(['Eb','Bb','G','C','F'],(-12,0,0,12,12)))]
    # introduction: piano alone with the horn answering
    for q,(x,d) in enumerate((('Bb5',1),('G5',1),('D5',1),('Bb4',1),('Ab5',1),('F5',1),('D5',1),('B4',1),('G5',1.5),('F5',.5),('Eb5',2))):
        b.n('piano',x,[0,1,2,3,4,5,6,7,8,9.5,10][q],d,62)
    b.line('trumpet',[('D5',1),('C5',.5),('Bb4',.5),('Ab4',1),(None,1)],12,70)
    s1=16;b.line('trumpet',a1,s1,82)
    def pads(k0,k1,who,v,lo=52):
        for k in range(k0,k1):
            c=form[k];cs=c if len(c)==2 else [c[0]];L=4/len(cs)
            for j,ch in enumerate(cs):
                pc=sorted((N[x]-lo)%12+lo for x in CH[ch])
                for w,x in zip(who,pc):b.n(w,x,k*4+j*L,L,v)
    pads(4,12,['sax2','sax3','sax0'],50);pads(12,20,['bone0','bone1','bone2'],46,50);pads(20,28,['sax0','sax1','sax2','sax3'],48,55);pads(28,36,['bone0','bone1','bone2'],56,50)
    # second strain: clarinet on top, saxophones in harmony below it
    def sect(L,at,k0,lead,v):
        t=at
        for note,d in L:
            if note:
                c=form[int(t)//4];ch=c[0] if len(c)==1 or t%4<2 else c[1];m=p(note);a,e=b.n(lead,m+12 if lead=='clar' else m,t,d,v,.015)
                if d>=1.5:b.vib(lead,a,e,220,5.6)
                b.n('sax0',m,t,d,v-14,.02)
                for w,x in zip(('sax1','sax2','sax3'),under(m,ch)):b.n(w,x,t,d,v-18,.02)
            t+=d
    s2=s1+32;sect(a2,s2,12,'clar',80)
    s3=s2+32;b.line('tenor',mB,s3,88,.05,tr=-12)
    for k,(x,d) in {22:('Eb5',2),23:('B4',2),26:('A4',2)}.items():b.line('trumpet',[(x,d)],k*4+2,52)
    s4=s3+32;sect(a3,s4,28,'clar',86)
    s5=s4+32;b.line('trumpet',[('B4',1.5),('C5',.5),('Eb5',2),('D5',3),('Bb4',1),('C5',2),('D5',2),('Eb5',4),('G5',4)],s5,72)
    pads(36,41,['sax2','sax3','sax0','sax1'],52)
    return b,s5*b.b+34
def nineteen():
    b=Band(63,.5);b.ins('cornet',56,vol=84,pan=60,rev=80);b.ins('horn',60,vol=76,pan=46,rev=80);b.ins('horn2',60,vol=70,pan=80,rev=80);b.ins('euph',57,vol=78,pan=72,rev=80);b.ins('tuba',58,vol=92,pan=64,rev=60);b.ins('flug',60,vol=70,pan=38,rev=80);b.ins('piano',0,vol=70,pan=64,rev=60)
    CH.update({'F':['F','A','C'],'Bb':['Bb','D','F'],'C':['C','E','G'],'C7_':['C','E','G','Bb'],'Dm':['D','F','A'],'Gm':['G','Bb','D'],'G7':['G','B','D','F'],'A7':['A','Db','E','G'],'F7':['F','A','C','Eb'],'Bbm':['Bb','Db','F']})
    mel=[('F5',2),('E5',1),('D5',1),('C5',2),('A4',2),('Bb4',2),('D5',1),('C5',1),('A4',3),('A4',1),('D5',2),('C5',1),('Bb4',1),('A4',2),('F4',2),('G4',1.5),('A4',.5),('B4',2),('C5',3),('C5',1)]
    mel2=[('F5',2),('E5',1),('D5',1),('C5',2),('A4',2),('Bb4',2),('D5',1),('F5',1),('E5',3),('E5',1),('F5',1.5),('G5',.5),('A5',2),('G5',1),('F5',1),('D5',2),('C5',2),('A4',1),('G4',1),('F4',3),(None,1)]
    mid=[('A4',1.5),('Bb4',.5),('C5',2),('D5',1.5),('C5',.5),('A4',2),('Bb4',1.5),('C5',.5),('D5',2),('C5',4),('F5',2),('Eb5',2),('D5',2),('Db5',2),('C5',2),('D5',1),('E5',1),('C5',3),('C5',1)]
    c1=['F','F','Bb','F','Bb','F','G7','C7_'];c2=['F','F','Bb','A7','Dm','Bb','F/C','F'];c3=['F','Dm','Bb','F','F7','Bb/Bbm','C','C7_'];CH['F/C']=['C','F','A']
    form=[x for x in c1+c2+c3+c2]
    def fill(k0,ch,v,who=('flug','horn','horn2','euph')):
        t=k0*4
        for j,c in enumerate(ch):
            cs=c.split('/') if c=='Bb/Bbm' else [c]
            if c=='F/C':cs=['F/C','C7_']
            L=4/len(cs)
            for i,x in enumerate(cs):
                pc=sorted((N[y]-53)%12+53 for y in CH[x][:4]);v_=v+(-2+j%3)
                for w,n in zip(who,pc[::-1]):a,e=b.n(w,n,t+j*4+i*L,L,v_,.02,.99)
                r=N[CH[x][0]];b.n('tuba',r+(36 if r<8 else 24),t+j*4+i*L,L,v_+8,.02,.97)
    def pno(k0,ch,v):
        t=k0*4
        for j,c in enumerate(ch):
            x='F/C' if c=='F/C' else c.split('/')[0];pc=[N[y] for y in CH[x][:3]]
            b.n('piano',pc[0]+36,t+j*4,3.8,v)
            for q in range(4):[b.n('piano',n+60,t+j*4+q,.9,v-12+(4 if q==0 else 0)) for n in pc]
    pno(0,c1,50);t=0
    for x,d in mel:b.n('piano',p(x)+12,t,d,70) if x else 0;t+=d
    b.line('cornet',mel2,32,72);fill(8,c2,44);b.line('euph',mid,64,86,tr=-12);fill(16,c3,48,('flug','horn','horn2'));b.line('cornet',mel2[:-2],96,90)
    b.line('flug',mel2[:-2],96,60,tr=-12);fill(24,c2,62);b.n('cornet','F4',124,4,60);b.rit=118
    return b,33*4*b.b+7
def master(wav,out,sec,old):
    sr,x=wavfile.read(wav);x=x.astype(np.float64)/32768;x=x[:int(sec*sr)];m=x.mean(1);s=(x[:,0]-x[:,1])/2
    lo,hi,wid=old;f=lambda y:sosfilt(butter(2,hi,'low',fs=sr,output='sos'),sosfilt(butter(2,lo,'high',fs=sr,output='sos'),y))
    m=f(m);s=f(s)*wid;m/=np.abs(m).max();s/=max(1e-9,np.abs(x).max());m=np.tanh(m*1.5)/np.tanh(1.5)
    # the gentlest unsteadiness of a turntable, and no hiss
    t=np.arange(len(m))/sr;w=t+.0011*np.sin(2*np.pi*.55*t)+.00012*np.sin(2*np.pi*6.1*t);m=np.interp(w,t,m);s=np.interp(w,t,s)
    y=np.stack([m+s,m-s],1);fade=np.minimum(1,np.minimum(t/.05,(sec-t)/4)).clip(0,1);y*=fade[:,None];y*=.72/np.abs(y).max();wavfile.write('/tmp/mm.wav',sr,(y*32767).astype(np.int16))
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i','/tmp/mm.wav','-c:a','libvorbis','-q:a','5',out],check=True);print(out,round(sec,1),'s rms',round(float(y.std()),3))
for fn,o,old in((forties,'m1944.ogg',(110,6800,.45)),(nineteen,'m1918.ogg',(130,5200,.35))):
    b,sec=fn();b.m.write('/tmp/m.mid');subprocess.run(['fluidsynth','-ni','-g','.6','-r','48000','-o','synth.reverb.room-size=.62','-o','synth.reverb.level=.5','-F','/tmp/m.wav','/usr/share/sounds/sf2/FluidR3_GM.sf2','/tmp/m.mid'],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);sec=min(sec,b.m.get_end_time()+3);master('/tmp/m.wav',o,sec,old)
