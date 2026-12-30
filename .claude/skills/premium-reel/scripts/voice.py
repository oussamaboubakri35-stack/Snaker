#!/usr/bin/env python3
"""The person's own recording: cleaned, cut into sentences, every word with its time. In the project folder:
  voice.py clean RECORDING             -> me/clean.wav and the start / end of every sentence
  voice.py words [MODEL]               -> the words with their times (default: a Tunisian Derja model; for others e.g. openai/whisper-small)
  voice.py check FILE FROM TO          -> what is understood in a finished video between two seconds (proof that the music does not cover the voice)
Run "words" and "check" when no render is running: both need the whole processor.
"""
import json,subprocess,sys,numpy as np
def ld(f,sr=16000,*o): return np.frombuffer(subprocess.run(['ffmpeg','-v','error',*o,'-i',f,'-vn','-ac','1','-ar',str(sr),'-f','f32le','-'],capture_output=True).stdout,np.float32).copy()
def asr(model):
    import torch; from transformers import WhisperForConditionalGeneration,WhisperProcessor,pipeline
    P=WhisperProcessor.from_pretrained(model); m=WhisperForConditionalGeneration.from_pretrained(model); g=m.generation_config
    if 'small' in model and not getattr(g,'alignment_heads',None): g.alignment_heads=[[5,3],[5,9],[8,0],[8,4],[8,7],[8,8],[9,0],[9,7],[9,9],[10,5]]
    if getattr(g,'no_timestamps_token_id',None) is None: g.no_timestamps_token_id=50363
    return pipeline('automatic-speech-recognition',model=m,tokenizer=P.tokenizer,feature_extractor=P.feature_extractor)
DERJA='TheBiggyBang/whisper-small-tunisian-derja'; how=lambda M:{'language':'arabic','task':'transcribe'} if 'tunisian' in M else {'task':'transcribe'}
if sys.argv[1]=='clean':
    subprocess.run(['ffmpeg','-v','error','-y','-i',sys.argv[2],'-ac','1','-ar','48000','-af','highpass=f=85,afftdn=nr=10:nf=-52:tn=1,equalizer=f=230:t=q:w=1:g=-4.5,equalizer=f=480:t=q:w=1.2:g=-2,equalizer=f=2800:t=q:w=0.9:g=7,equalizer=f=4200:t=q:w=1.2:g=3,highshelf=f=7000:g=4,deesser=i=0.3:f=0.5,acompressor=threshold=-24dB:ratio=3.2:attack=5:release=90:makeup=3,acompressor=threshold=-12dB:ratio=6:attack=1:release=50,alimiter=limit=0.9','me/clean.wav'],check=True)
    y=ld('me/clean.wav'); S=np.abs(np.fft.rfft(ld(sys.argv[2])))**2; q=np.fft.rfftfreq(len(y),1/16000)[:len(S)]; S=S[:len(q)]; b=lambda a,c:10*np.log10(S[(q>=a)&(q<c)].sum()/S[q>80].sum()+1e-9); print('raw sound: low %.0f dB, clear part (1-4 kHz) %.0f dB; the cleaning is made for a phone (about -14); lower the 2800 Hz gain if yours is above -9'%(b(80,300),b(1000,4000)))
    e=20*np.log10(np.sqrt((y[:len(y)//320*320].reshape(-1,320)**2).mean(1))+1e-7); f,p=np.percentile(e,15),np.percentile(e,95); on=e>f+.38*(p-f); i=0; out=[]
    while i<len(on):
        if not on[i]: i+=1; continue
        j=i; g=0
        while j<len(on) and g<27: g=0 if on[j] else g+1; j+=1
        a,c=i*.02,(j-g)*.02; i=j
        if c-a>.25: out.append([round(a,2),round(c,2)])
    json.dump(out,open('me/parts.json','w')); print(out)
elif sys.argv[1]=='words':
    M=sys.argv[2] if len(sys.argv)>2 else DERJA; p=asr(M); y=ld('me/clean.wav')
    for a,b in json.load(open('me/parts.json')):
        a=max(0,a-.1); r=p({'raw':y[int(a*16000):int((b+.25)*16000)],'sampling_rate':16000},return_timestamps='word',generate_kwargs=how(M)); print([(c['text'].strip(),round(c['timestamp'][0]+a,2),round((c['timestamp'][1] or 0)+a,2)) for c in r['chunks']],flush=True)
else:
    f,a,b=sys.argv[2:5]; M=sys.argv[5] if len(sys.argv)>5 else DERJA; print(asr(M)({'raw':ld(f,16000,'-ss',a,'-to',b),'sampling_rate':16000},generate_kwargs=how(M))['text'])
