#!/usr/bin/env python3
"""usage: beat.py SONG [SECOND]     finds the length of one bar, the strong beats and the drops, and says what to write in "song" of film.json.
SECOND: where the person wants the song to begin (for example 74 for 1:14); the film needs its big hit 5.79 seconds after the beginning."""
import subprocess,sys,numpy as np
from scipy.signal import stft
sr=22050; a0=float(sys.argv[2]) if len(sys.argv)>2 else 0
y=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss',str(max(0,a0-2)),'-t','75','-i',sys.argv[1],'-ac','1','-ar',str(sr),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32); hop=64
f,t,Z=stft(y,sr,nperseg=1024,noverlap=1024-hop,boundary=None); S=abs(Z); t=t+max(0,a0-2)
def rise(a,b): z=np.log(S[(f>=a)&(f<b)].sum(0)+1e-5); return np.r_[np.zeros(4),np.maximum(0,z[4:]-z[:-4])]
low,high=rise(30,130),rise(4000,10000); on=low/low.std()+.6*high/high.std(); T=t-t[0]
def fold(P,x,n=64): i=((T/P)%1*n).astype(int); return np.bincount(i,x,n)/np.bincount(i,minlength=n)
def score(P): h=fold(P,on); return h.max()/h.mean()
c=np.arange(1.70,2.40,.001); s=np.array([score(P) for P in c]); P=c[s.argmax()]; P=max(np.arange(P-.002,P+.002,.0002),key=score)
h=fold(P,low,32); ph=t[0]+(h.argmax()+.5)/32*P; e=(S[f<120]**2).sum(0); E=lambda a,b: 10*np.log10(e[(t>=a)&(t<b)].mean()+1e-12) if ((t>=a)&(t<b)).any() else -99
print(f'one bar = {P:.4f} s  ({240/P:.1f} beats per minute)'); L=[]
for n in range(200):
    b=ph+n*P
    if b>t[-1]-2*P: break
    L.append((E(b,b+P)-E(b-P,b),b))
print('strong beats:',' '.join(f'{b:.2f}' for _,b in L[:12]),'...'); print('drops (bass comes back):',', '.join(f'{b:.2f} s (+{g:.0f} dB)' for g,b in sorted(L,reverse=True)[:4]))
b=min((b for _,b in L if b>=a0+4.2),default=L[0][1],key=lambda b:abs(b-(a0+5.79))); print(f'write:  "song": {{"file": "song.mp3", "from": {b-5.79:.2f}, "bar": {P:.4f}}}     (big hit at {b:.2f} s of the song)')
