#!/usr/bin/env python3
"""Sound of the film: soft keys and pad, a light beat, a breath before every cut, a small tick for every word, a pop for every dot, a low hit on the last bar.
usage: mix.py OUT.wav [--no-music]     film.json may hold "sound": {"voice": [[start, end, at], ...] of me/clean.wav, "music": {"file": song, "drop": second that lands on the last bar}}"""
import json,subprocess,sys,mido,numpy as np
from scipy.ndimage import uniform_filter1d
from scipy.signal import butter,fftconvolve,sosfilt
sr=48000; J=json.load(open('film.json')); D=J['dur']; N=int(D*sr); S=J['scenes']; Q=J.get('sound',{}); B=J['beat']; rng=np.random.default_rng(4); g=np.arange(N)/sr
def ld(f,ch=2):
    a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac',str(ch),'-ar',str(sr),'-f','f32le','-'],capture_output=True).stdout,np.float32).astype(float); return a.reshape(-1,ch) if ch>1 else a
def band(notes,name):
    m=mido.MidiFile(ticks_per_beat=480); tr=mido.MidiTrack(); m.tracks.append(tr); ev=[]; T=lambda s:int(s*960)
    for ch,pg in {(n[2],n[3]) for n in notes if n[2]!=9}: ev.append((0,0,mido.Message('program_change',channel=ch,program=pg)))
    for t,l,ch,pg,nt,v in notes: ev+=[(T(t),2,mido.Message('note_on',channel=ch,note=int(nt),velocity=int(np.clip(v,1,127)))),(T(t+l),1,mido.Message('note_off',channel=ch,note=int(nt)))]
    last=0
    for t,_,e in sorted(ev,key=lambda q:q[:2]): e.time=t-last; last=t; tr.append(e)
    m.save(name+'.mid'); subprocess.run(['fluidsynth','-ni','-q','-g','.6','-r',str(sr),'-F',name+'.wav','/usr/share/sounds/sf2/FluidR3_GM.sf2',name+'.mid'],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); a=ld(name+'.wav')[:N]; return np.vstack([a,np.zeros((N-len(a),2))])
fx=np.zeros((N,2)); X={k:ld(f'sfx/{k}.flac') for k in 'swish whoosh shutter thump drop boom lego'.split()}
def put(a,t,v,sp=1,pan=0,cut=None):
    a=a[(np.arange(int(len(a)/sp))*sp).astype(int)]; a=a[:int(cut*sr)] if cut else a; a=a/np.abs(a).max(); i=int(t*sr); j=max(0,-i); i=max(0,i); m=min(len(a)-j,N-i)
    if m>0: fx[i:i+m]+=a[j:j+m]*v*np.array([1-max(0,pan),1+min(0,pan)])
def tone(t,f0,f1,l,v,pan=0):
    n=int(l*sr); q=np.arange(n)/sr; f=f1+(f0-f1)*np.exp(-q*30); a=np.sin(2*np.pi*np.cumsum(f)/sr)*np.exp(-q*6.9/l)*np.minimum(1,q*900); put(np.stack([a,a],1),t,v,1,pan)
click=np.stack([rng.normal(size=1200)*np.exp(-np.arange(1200)/90)]*2,1); click=sosfilt(butter(2,[2200,7000],'band',fs=sr,output='sos'),click,axis=0)
for k,s in enumerate(S):
    if k: put(X['whoosh'],s['t']-.34,.34,1.25,(-1)**k*.3); put(X['swish'],s['t']-.10,.30,1.1,(-1)**k*-.3); tone(s['t'],90,42,.5,.28)
    W=[(w[1],l['z']) for b in(s.get('text'),s.get('note'),s.get('bar',{}).get('text')) if b for l in b['lines'] for w in l['w']]
    for a,z in W: put(click,s['t']+a,.045 if z<70 else .10,1+.12*rng.normal(),.4*rng.uniform(-1,1)); z>=100 and tone(s['t']+a,240,120,.12,.10)
    for i,a in enumerate(s.get('at',[])): tone(s['t']+a,520+90*i,780+120*i,.16,.17); put(click,s['t']+a,.14)
    if s['type']=='colors': [tone(s['t']+.15+.09*i,700+160*i,900+160*i,.14,.10) for i in range(len(s['swatches']))]
    if s['type']=='detail': [tone(s['t']+.4+.05*i,2400+300*i,2600+300*i,.5,.035) for i in range(4)]
    if 'bar' in s: put(X['swish'],s['t']+s['strike'][3]-.05,.4,1.4); put(X['thump'],s['t']+s['bar']['at'],.6); put(X['boom'],s['t']+s['bar']['at'],.42,1,0,2.6); tone(s['t']+s['bar']['at'],120,36,1.3,.5)
MU=np.zeros((N,2)); M=Q.get('music')
if '--no-music' in sys.argv: pass
elif M: a=ld(M['file']); i=int((M['drop']-S[-1]['t']-S[-1]['bar']['at'])*sr); a=np.vstack([np.zeros((max(0,-i),2)),a[max(0,i):]])[:N]; MU[:len(a)]=a
else:
    CH=[(45,[60,64,67,71]),(41,[60,64,67,69]),(48,[59,64,67,71]),(43,[59,62,66,69])]; n=[]; nb=int(D/B); last=int((S[-1]['t']+S[-1]['bar']['at'])/B)
    for b in range(0,nb,4):
        r,c=CH[(b//4)%4]; t=b*B; l=min(4*B,D-t-.4)
        if l<=.3: continue
        n+=[(t,l,0,89,q,50) for q in c]+[(t+i*.018,l*.9,1,4,q,58) for i,q in enumerate(c)]+[(t,l*.9,2,32,r-0,72)]
        for j,(o,p) in enumerate(((.5,2),(1.5,3),(2,1),(2.75,2),(3.5,3))):
            if t+o*B<D-.6: n.append((t+o*B,.5,3,11,c[p]+12,44+6*(j%2)))
    for b in range(nb-1):
        t=b*B
        if b>=5: n+=[(t+B/2,.1,9,0,42,34)]+([(t,.1,9,0,36,72)] if b%4==0 or b%8==5 else [])+([(t,.1,9,0,37,48)] if b%4==2 else [])
        if b>=last: n+=[(t,.1,9,0,36,86)] if b%2==0 else []
    MU=band(n,'keys')
vo=np.zeros(N)
if Q.get('voice'):
    c=ld('me/clean.wav',1)
    for a0,b0,at in Q['voice']:
        a0=max(0,a0-.08); a=c[int(a0*sr):int((b0+.18)*sr)].copy(); f=int(.02*sr); a[:f]*=np.linspace(0,1,f); a[-3*f:]*=np.linspace(1,0,3*f); a*=.72/np.sort(np.abs(a))[-int(.002*len(a))]; i=int((at-.08)*sr); m=min(len(a),N-i); vo[i:i+m]+=np.tanh(a[:m]*1.1)/1.1
if MU.any(): MU*=(.055 if vo.any() else .11)/np.sqrt((MU**2).mean())
ir=rng.normal(size=(int(1.4*sr),2))*np.exp(-np.arange(int(1.4*sr))/sr*5)[:,None]; ir=sosfilt(butter(2,[300,7000],'band',fs=sr,output='sos'),ir,axis=0); ir/=np.sqrt((ir**2).sum(0)); fx=fx+.16*np.stack([fftconvolve(fx[:,i],ir[:,i])[:N] for i in(0,1)],1)
e=uniform_filter1d(np.abs(vo),int(.22*sr)); duck=(1-.6*np.clip(e/.035,0,1))[:,None]; o=(MU*duck+fx*(1-.35*np.clip(e/.035,0,1))[:,None])+vo[:,None]*1.5; o*=np.interp(g,[0,.05,D-.7,D],[0,1,1,0])[:,None]; o=np.tanh(o*1.1)
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(sr),'-ac','2','-i','-','-af','loudnorm=I=-15:TP=-1.5:LRA=11','-ar','48000',sys.argv[1]],input=o.astype(np.float32).tobytes())
r=lambda a:20*np.log10(np.sqrt((a**2).mean())+1e-6); print('music %.0f  effects %.0f  voice %.0f dB'%(r(MU),r(fx),r(vo)))
