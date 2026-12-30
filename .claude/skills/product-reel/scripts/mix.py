#!/usr/bin/env python3
"""The sound: war drums and a clock that speed up to the freeze, effects on every camera move, the person's voice, and music.
usage: mix.py OUT.wav [--no-music]      (in the project folder)
mix.json = {"music": {"file": "song.mp3", "drop": second of its drop} or null, "voice": [[start, end, at], ...]}     start / end from voice.py clean, at = second in the film
Without music: strings, brass and a playful pizzicato are played instead. --no-music leaves the song out (a version to post with the song from Instagram's own library).
"""
import json,os,subprocess,sys,mido,numpy as np
from scipy.ndimage import uniform_filter1d
from scipy.signal import butter,fftconvolve,sosfilt
sr=48000; C=json.load(open('cfg.json'))['cfg']; Q=json.load(open('mix.json')); MUS=None if '--no-music' in sys.argv else Q.get('music'); OWN=not Q.get('music')
NOTES=OWN      # my own music (strings, brass, pizzicato) only when the person gives none: two pieces with notes fight each other
D=C['dur']; N=int(D*sr); rng=np.random.default_rng(3); BANK='/usr/share/sounds/sf2/FluidR3_GM.sf2'
def ld(f,ch=2,af=''):
    b=subprocess.run(['ffmpeg','-v','error','-i',f]+(['-af',af] if af else [])+['-ac',str(ch),'-ar',str(sr),'-f','f32le','-'],capture_output=True).stdout; a=np.frombuffer(b,np.float32).astype(float); return a.reshape(-1,ch) if ch>1 else a
def band(notes,name):
    "notes = (time, length, channel, program, note, velocity); channel 9 = drums"
    m=mido.MidiFile(ticks_per_beat=480); tr=mido.MidiTrack(); m.tracks.append(tr); ev=[]; T=lambda s:int(s*960)
    for ch,pg in {(n[2],n[3]) for n in notes if n[2]!=9}: ev.append((0,0,mido.Message('program_change',channel=ch,program=pg)))
    for t,l,ch,pg,nt,v in notes: ev+=[(T(t),2,mido.Message('note_on',channel=ch,note=int(nt),velocity=int(np.clip(v,1,127)))),(T(t+l),1,mido.Message('note_off',channel=ch,note=int(nt)))]
    last=0
    for t,_,e in sorted(ev,key=lambda q:q[:2]): e.time=t-last; last=t; tr.append(e)
    m.save(f'{name}.mid'); subprocess.run(['fluidsynth','-ni','-q','-g','.6','-r',str(sr),'-R','0','-C','0','-F',f'{name}.wav',BANK,f'{name}.mid'],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); a=ld(f'{name}.wav'); o=np.zeros((N,2)); n=min(N,len(a)); o[:n]=a[:n]; return o
def room(a,sec,wet):
    n=int(sec*sr); ir=rng.normal(size=(n,2))*np.exp(-np.arange(n)/sr*6.9/sec)[:,None]; ir=sosfilt(butter(2,[180,6500],'band',fs=sr,output='sos'),ir,axis=0); ir/=np.sqrt((ir**2).sum(0)); return a+wet*np.stack([fftconvolve(a[:,i],ir[:,i])[:len(a)] for i in(0,1)],1)
Z,ED,CK,PH,FU,BO,EN=[C[k] for k in('zero','ed','click','phone','full','boom','end')]; H=C['hits']
# 1. countdown: war drums, heart, tremolo strings that climb, brass on every camera hit
n=[]; x=.42; k=0
while x<Z-.05:
    p=x/Z; step=.62-.47*p**1.4; n+=[(x,.5,0,116,38 if k%4 else 33,62+60*p),(x,.4,1,47,36,40+60*p)]; k+=1
    if p>.45: n.append((x+step/2,.3,0,116,45,45+50*p))
    x+=step
for j in range(8*NOTES):
    t0=j*Z/8; b=50+j; n+=[(t0,Z/8+.08,2,44,q,38+10*j) for q in(b,b+1,b+7,b+12)]+[(t0,Z/8+.05,3,43,26+(j%2),70+6*j)]
if not NOTES: n+=[v for h in H[1:-1] for v in((h,1,9,0,49,70),(h,.5,1,116,31,112))]
for h in H[1:-1]*NOTES: n+=[(h,1.1,4,61,q,118) for q in(29,36,41)]+[(h,.9,5,57,q,112) for q in(29,41)]+[(h,1.2,6,55,41,92),(h,1,9,0,49,82)]
if NOTES: n+=[(max(0,Z-2.3),2.35,7,119,60,120)]
dram=band(n,'m1'); g=np.arange(N)/sr; dram*=np.interp(g,[0,.4,Z-.02,Z+.0],[.5,.75,1.25,0])[:,None]; dram=room(dram,2.2,.55)*np.interp(g,[0,Z,Z+.03],[1,1,.0])[:,None]
clock=np.zeros((N,2)); x=0.; i=0
while x<Z-.02:
    p=x/Z; L=int(.09*sr); q=np.arange(L)/sr; f=(1850,1420)[i%2]; c=(np.sin(2*np.pi*f*q)*np.exp(-q*70)+.7*np.sin(2*np.pi*f*2.93*q)*np.exp(-q*120)+.5*rng.normal(size=L)*np.exp(-q*420)); a=int(x*sr); clock[a:a+L]+=c[:min(L,N-a),None]*(.12+.16*p); x+=.5 if p<.42 else .25 if p<.75 else .125; i+=1
clock=1.7*room(clock,1.6,.8)*np.interp(g,[0,Z,Z+.03],[1,1,0])[:,None]
r=int(3.2*sr); q=np.arange(r)/sr; f=np.interp(q,[0,3.2],[110,880]); rise=np.sin(2*np.pi*np.cumsum(f)/sr)*.35+np.sin(2*np.pi*np.cumsum(f*1.498)/sr)*.25; nz=sosfilt(butter(2,1200,'high',fs=sr,output='sos'),rng.normal(size=r))*.22; rise=(rise+nz)*(q/3.2)**2.6; R=np.zeros((N,2)); a=int((Z-3.2)*sr); R[a:a+r]+=rise[:,None]*.34
sub=np.zeros((N,2))
def drop(t,f0,f1,l,gn):
    m=int(l*sr); q=np.arange(m)/sr; f=f1+(f0-f1)*np.exp(-q*5); w=np.tanh(1.6*np.sin(2*np.pi*np.cumsum(f)/sr))*np.exp(-q*3/l)*np.minimum(1,q*200); a=int(t*sr); e=min(N-a,m); sub[a:a+e]+=w[:e,None]*gn
for h in H[1:-1]: drop(h,95,38,1.0,.34)
# tape stop when the time freezes
s0=int((Z-.5)*sr); seg=(dram+clock+R)[s0:int((Z-.02)*sr)]; m=int(.75*sr); ph=np.cumsum(np.linspace(1,0,m)**1.3); ph=len(seg)-1-(ph[-1]-ph)*1.0; ph=np.clip(ph,0,len(seg)-1); stop=np.zeros((N,2)); a=int(Z*sr)
ph=np.cumsum(np.linspace(1,0,m)**1.3)%(len(seg)-1); stop[a:a+m]=np.stack([np.interp(ph,np.arange(len(seg)),seg[:,i]) for i in(0,1)],1)*np.linspace(.9,0,m)[:,None]
# 2. playful: pizzicato, bassoon, snaps
n=[]; bt=60/122; t=ED+.75; i=0; prog=[48,45,41,43]; mel=[0,None,4,7,None,9,7,None,4,None,2,4,None,0,-1,None]
while t<BO-1.0:
    if not(CK-.12<t<CK+.45):
        b=prog[(i//16)%4]; e=i%16
        if e%4==0: n+=[(t,.16,0,70,b-12+(7 if e%8 else 0),84)]
        if e%4==2: n+=[(t,.12,1,45,b+12+q,64) for q in(0,4 if b!=45 else 3,7)]+[(t,.1,9,0,39,58)]
        if mel[e] is not None: n+=[(t,.12,1,45,b+24+mel[e]-(1 if b==45 and mel[e]==4 else 0),88),(t,.12,2,12,b+24+mel[e],46)]
        if e%2: n.append((t,.05,9,0,70,46))
    t+=bt/2; i+=1
play=room(band(n,'m2'),.9,.22)
# 3. run to the hit and the ending groove
n=[(FU-.75,1.5,0,119,60,120)]; x=FU
while x<BO-.05: n+=[(x,.2,1,116,38,115),(x,.2,2,47,41,110)]; x+=.1
n+=[(BO,2,3,55,q,127) for q in(36,48)]+[(BO,2,4,61,q,125) for q in(29,36,41,48)]+[(BO,2,9,0,49,120),(BO,2,9,0,57,110),(BO,2,1,116,31,127)]
t=EN; i=0
while t<D-.75:
    e=i%8; b=[41,41,44,46][(i//8)%4]; 
    if e in(0,3,6): n+=[(t,.2,9,0,36,120),(t,.18,5,38,b-12,112)]
    if e in(2,6): n+=[(t,.2,9,0,38,104),(t,.2,9,0,39,100)]
    n.append((t,.05,9,0,42,64 if e%2 else 82))
    if e in(0,3): n+=[(t,.16,6,61,b+12+q,104) for q in(0,3,7,12)]
    t+=60/104/2; i+=1
n+=[(t,1.2,6,61,q,122) for q in(41,53,56,60,65)]+[(t,1.2,9,0,49,120),(t,.3,9,0,36,127),(t,1,1,116,33,120)]
fin=room(band(n,'m3'),1.2,.22)
fx=np.zeros((N,2)); S={k:ld(f'sfx/{k}.flac') for k in 'impact boom slam swish whoosh switch hiss water power shutter thump drop'.split()}
def put(a,t,g=1.,st=0,ln=None,sp=1.):
    a=a[int(st*sr):]
    if sp!=1: a=np.stack([np.interp(np.arange(0,len(a)-1,sp),np.arange(len(a)),a[:,i]) for i in(0,1)],1)
    a=a[:int(ln*sr)].copy() if ln else a.copy(); f=min(len(a),int(.03*sr)); a[-f:]*=np.linspace(1,0,f)[:,None]; i=int(t*sr); a=a[max(0,-i):]; i=max(i,0); m=min(len(a),N-i); fx[i:i+m]+=a[:m]*g
for h in H[1:6]: put(S['whoosh'],h-.28,.75,sp=1.25); put(S['impact'],h,.42,0,1.6)
put(S['whoosh'],0,.8,sp=1.4); put(S['whoosh'],ED-.12,.4,sp=1.3); put(S['swish'],CK-.75,.5,sp=.8); put(S['switch'],CK-.05,1.7); drop(CK,420,60,.4,.16); put(S['swish'],CK+.25,.45)
put(S['whoosh'],PH-.12,.8,sp=1.15)
for q in C['sw']: put(S['swish'],q-.06,.9,sp=1.15); put(S['shutter'],q+.14,.4); drop(q+.02,300,120,.18,.12)
put(S['whoosh'],FU-.55,.9,sp=.85); put(S['impact'],BO,1.); put(S['slam'],BO,.7); put(S['boom'],BO,.6,0,3); put(S['hiss'],BO+.12,.5); put(S['water'],BO+.15,.8,0,2.4); drop(BO,150,30,1.6,.55); put(S['whoosh'],EN-.15,.7); put(S['thump'],EN,.9)
for i in range(3): put(S['swish'],EN+.25+i*.1,.35,sp=1.3)
vo=np.zeros(N)
clean=ld('me/clean.wav',1) if Q.get('voice') else None
for a0,b0,at in Q.get('voice',[]):          # [start, end] of a sentence in me/clean.wav, moment in the film
    a0=max(0,a0-.08); a=clean[int(a0*sr):int((b0+.18)*sr)].copy(); f=int(.02*sr); a[:f]*=np.linspace(0,1,f); a[-3*f:]*=np.linspace(1,0,3*f); a=a/np.sort(np.abs(a))[-int(.002*len(a))]*.72; a=np.tanh(a*1.1)/1.1; i=int((at-.08)*sr); m=min(len(a),N-i); vo[i:i+m]+=a[:m]
vo+=.10*sosfilt(butter(2,[300,5000],'band',fs=sr,output='sos'),np.roll(vo,int(.021*sr)))
rms=lambda a,t0,t1:np.sqrt((a[int(t0*sr):int(t1*sr)]**2).mean())
dram*=(.17 if NOTES else .10)/rms(dram,Z-2.5,Z-.1); g=np.arange(N)/sr; MX=np.zeros((N,2))
if NOTES: play*=.075/rms(play,ED+1,CK-.3); fin*=.15/rms(fin,EN+.2,D-1); fin*=np.interp(g,[0,BO,BO+.01,EN-.05,EN],[1,1,.5,.5,1])[:,None]
else: play*=0; fin*=0; R*=0; stop*=0; clock*=.7
if MUS:                                        # their music: its drop lands on the explosion, it stops when time stops, comes back as if under water, opens with the phone
    M=ld(MUS['file']); i=int((MUS['drop']-BO)*sr); M=np.vstack([np.zeros((max(0,-i),2)),M[max(0,i):]])[:N]; M=np.vstack([M,np.zeros((N-len(M),2))])
    low=sosfilt(butter(3,620,'low',fs=sr,output='sos'),M,axis=0); w=np.interp(g,[ED,ED+.4,PH-.1,PH+.25],[0,1,1,0])[:,None]; MX=M*(1-w)+low*1.5*w
    q0=int((Z-.02)*sr); m0=int(.55*sr); ph=np.cumsum(np.linspace(1,0,m0)**1.2); MX[q0:q0+m0]=np.stack([np.interp(q0+ph,np.arange(N),M[:,c]) for c in(0,1)],1)*np.linspace(1,0,m0)[:,None]; r0=int(.4*sr); MX[q0+m0:q0+m0+r0]*=np.linspace(0,1,r0)[:,None]
    MX*=np.interp(g,[0,2,Z,PH,FU,BO-.12,BO-.06,BO],MUS.get('level',[2.1,1.8,1.5,1.1,.95,.85,0,.72]))[:,None]*np.interp(g,[D-.9,D],[1,0])[:,None]*.95
e=uniform_filter1d(np.abs(vo),int(.22*sr)); amt=np.interp(g,[0,EN,EN+.1],[.74,.74,.80] if MUS else [.82,.82,.92]); duck=(1-amt*np.clip(e/.035,0,1))[:,None]
fxl=np.interp(g,[ED,ED+.1],[1,1 if NOTES else .75])[:,None]
o=((dram+clock+sub+fx)*fxl+R+stop+play+fin+MX)*duck+vo[:,None]*1.5; o=np.tanh(o*1.15)/1.1; f=int(.35*sr); o[-f:]*=np.linspace(1,0,f)[:,None]
if '--stems' in sys.argv:                 # the three sounds alone, for the waves drawn in the edit
    os.makedirs('ui',exist_ok=True)
    for k,z in(('voice',np.stack([vo,vo],1)),('fx',dram+clock+sub+fx),('music',MX+play+fin)): subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(sr),'-ac','2','-i','-',f'ui/{k}.wav'],input=z.astype(np.float32).tobytes())
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(sr),'-ac','2','-i','-','-af','loudnorm=I=-14:TP=-1.2:LRA=11','-ar','48000',sys.argv[1]],input=o.astype(np.float32).tobytes())
for a,b in((0,Z),(ED,PH),(PH,FU),(BO,EN),(EN,D)): print('%4.1f-%4.1f s   voice %3.0f  music %3.0f  effects %3.0f dB'%(a,b,*[20*np.log10(rms(z,a,b)+1e-6) for z in(vo[:,None],MX+play+fin,dram+clock+sub+fx)]))
