#!/usr/bin/env python3
"""usage: mix.py      in the project folder -> snd.wav (the song leads; backwards breaths, hits and ticks under it) and snd_fx.wav (only the effects, for adding the song inside Instagram)"""
import json
import subprocess,sys,numpy as np
from scipy.signal import butter,sosfilt,fftconvolve
sr=48000; J=json.load(open('film.json')); B=J['song']['bar']; D=round((5.79+16*B+3.13)*60)/60; N=int(D*sr); X='sfx/'; bar=lambda n,b=0:5.79+(n+b/4)*B; Q=B/4; rng=np.random.default_rng(3)
def ld(f,*a): return np.frombuffer(subprocess.run(['ffmpeg','-v','error',*a,'-i',f,'-ac','2','-ar',str(sr),'-f','f32le','-'],capture_output=True).stdout,np.float32).astype(float).reshape(-1,2)
S={k:ld(X+k+'.flac') for k in 'boom drop impact shutter slam swish switch thump whoosh lego'.split()}; fx=np.zeros((N,2))
def put(a,t,v,sp=1,pan=0,cut=None,rev=False,end=False):
    a=a[(np.arange(int(len(a)/sp))*sp).astype(int)]; a=a[:int(cut*sr)] if cut else a; a=a[::-1] if rev else a; a=a/np.abs(a).max(); i=int(t*sr)-(len(a) if end else 0); j=max(0,-i); i=max(0,i); m=min(len(a)-j,N-i)
    if m>0: fx[i:i+m]+=a[j:j+m]*v*np.array([1-max(0,pan),1+min(0,pan)])
def tone(t,f0,f1,l,v):
    n=int(l*sr); q=np.arange(n)/sr; f=f1+(f0-f1)*np.exp(-q*30); a=np.sin(2*np.pi*np.cumsum(f)/sr)*np.exp(-q*6.9/l)*np.minimum(1,q*900); put(np.stack([a,a],1),t,v)
mu=ld(J['song']['file'],'-ss',str(J['song']['from']),'-t',str(D)); mu=np.vstack([mu,np.zeros((max(0,N-len(mu)),2))])[:N]
# tape running backwards while everything goes back into the phone (1.86 -> 4.5): the song itself, reversed and faster and faster
def tape(a,b,v):
    n=int((b-a)*sr); x=np.linspace(0,1,n); sp=.5+3.2*x**2; pos=np.cumsum(sp); src=mu[:int(1.85*sr)][::-1]; pos=(pos%(len(src)-2)).astype(int); w=src[pos]; w=sosfilt(butter(2,[350,6500],'band',fs=sr,output='sos'),w,axis=0); fl=1+.25*np.sin(np.cumsum(sp)*2*np.pi*9/sr); w=w/np.abs(w).max()*(fl*np.minimum(1,x*8)*np.minimum(1,(1-x)*18)*(.45+.55*x))[:,None]; fx[int(a*sr):int(a*sr)+n]+=w*v
tp=np.zeros((N,2)); keep=fx; fx=tp; tape(1.86,4.5,.34); tape(bar(15),bar(16)-.06,.24); fx=keep
put(S['switch'],1.84,.5); put(S['boom'],4.54,.30,1.1,0,1.6); put(S['whoosh'],4.52,.5,.9,0,None,True,True)
for i,t in enumerate((.0,.37,.86)): put(S['thump'],t+.05,.34,1+.1*i)
for i in range(6): put(S['swish'],2.72+i*.055,.10,1.6)
big=[bar(0),bar(16)]
for t in big: put(S['whoosh'],t,.5,.8,0,None,True,True); put(S['impact'],t,.42,1,0,2.6); put(S['boom'],t,.34,1,0,2.4); tone(t,110,38,1.1,.4)
for n in(1,2,3,4,5,6,8,10,12,14): t=bar(n); s=(-1)**n; put(S['whoosh'],t+.02,.34,1.15,s*.3,None,True,True); put(S['swish'],t-.05,.24,1.0,-s*.35); tone(t,95,42,.45,.22)
for n in(3,6,11): # glass closing itself
    for i in range(16): put(S['lego'],bar(n)-.5+.5*(i/16)**.55,.05+.07*i/16,rng.uniform(1.5,2.6),rng.uniform(-.6,.6),.12)
    put(S['shutter'],bar(n)-.01,.3)
for b in(0,1,1.9): put(S['swish'],bar(1,b)-.06,.26,1.35)
for t in(bar(2,1),bar(2,3)): put(S['shutter'],t-.02,.42); put(S['switch'],t,.2)
put(S['slam'],bar(3)-.02,.30,1,0,None,True); 
for i in range(4): put(S['swish'],bar(5,i)-.12,.26,1.2,(-1)**i*.3); put(S['thump'],bar(5,i)+.10,.34,1.15)
for i in range(len(J['posts'])): t=bar(6)+.12+i*Q*5.3/len(J['posts']); put(S['swish'],t-.04,.30,1.1,(-1)**i*.35); put(S['drop'],t+.02,.16,1.5+.12*i,0,.5)
for v in range(3):
    for i in range(1,4): put(S['shutter'],bar(8+2*v,2*i)-.01,.34); put(S['swish'],bar(8+2*v,2*i)-.10,.16,1.4)
    for i in range(8): put(S['shutter'],bar(8+2*v)+.05+i*.10,.05+.012*i,1.5)
for i in range(12): put(S['swish'],bar(14)+.5+i*.24,.07+.008*i,1.4+.08*i,rng.uniform(-.7,.7))
put(S['swish'],bar(16,1)-.05,.3,1.2); put(S['switch'],bar(16,1.7),.3); put(S['switch'],bar(16,2.5),.18,1.3)
r=rng.normal(size=(int(.5*sr),2))*np.exp(-np.arange(int(.5*sr))/sr*11)[:,None]; r/=np.sqrt((r**2).sum(0)); fx=fx*.9+.10*np.stack([fftconvolve(fx[:,c],r[:,c])[:N] for c in(0,1)],1)
mu=mu/np.sqrt((mu**2).mean())*.17; t=np.arange(N)/sr; mu*=(np.minimum(1,t/.02)*np.clip((D-.05-t)/.75,0,1))[:,None]; fx*=np.clip((D-.02-t)/.4,0,1)[:,None]
for n,a in(('snd.wav',mu+(fx+tp*.9)*.62),('snd_fx.wav',fx*.8)):
    a=np.tanh(a*1.15)/1.15 if n=='snd.wav' else a; subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(sr),'-ac','2','-i','-','-af','loudnorm=I=-13.5:TP=-1.5:LRA=11' if n=='snd.wav' else 'alimiter=limit=.7:level=false','-ar','48000',n],input=a.astype(np.float32).tobytes(),check=True)
e=lambda a:20*np.log10(np.sqrt((a**2).mean())+1e-9); print('song',round(e(mu),1),'effects',round(e(fx*.42),1),'rewind part song/fx',round(e(mu[int(1.9*sr):int(4.5*sr)]),1),round(e(fx[int(1.9*sr):int(4.5*sr)]*.42),1))
