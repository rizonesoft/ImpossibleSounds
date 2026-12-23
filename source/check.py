"""Second, independent look at the finished files, written apart from the generator: headers, ends, pops, clipping, level, pitch.

    python3 check.py folder-with-the-three-sets   (needs Pillow, through look.py)"""
import sys,struct,os,hashlib
sys.path[:0]=[os.path.dirname(os.path.abspath(__file__))]
import numpy as np
from look import read
root=sys.argv[1]; SETS=('endless-rise','silk','four-notes'); EV=("startup","shutdown","notify","error","recycle","click"); bad=[]
N='C C# D Eb E F F# G Ab A Bb B'.split()
def head(p):
    b=open(p,'rb').read(); r=struct.unpack('<4sI4s4sIHHIIHH4sI',b[:44]); return b,r
def hpf(x,sr,f):
    X=np.fft.rfft(x); q=np.fft.rfftfreq(x.shape[-1],1/sr); return np.fft.irfft(X*(1/(1+np.exp(-(q-f)/150))),x.shape[-1])
rows=[]
for s in SETS:
    for e in EV:
        for kind,(ch,sr,bits) in (('masters',(2,48000,24)),('os-format',(1,22050,16))):
            p=f'{root}/{s}/{kind}/{e}.wav'; b,r=head(p)
            ok=r[0]==b'RIFF' and r[1]==len(b)-8 and r[2]==b'WAVE' and r[3]==b'fmt ' and r[4]==16 and r[5]==1 and r[6]==ch and r[7]==sr and r[8]==sr*ch*bits//8 and r[9]==ch*bits//8 and r[10]==bits and r[11]==b'data' and r[12]+44+(r[12]&1)<=len(b)
            x,_=read(p); n=x.shape[1]; pk=np.abs(x).max()
            clip=(np.abs(x)>=.999).sum(); ends=max(abs(x[:,0]).max(),abs(x[:,-1]).max()); dc=abs(x.mean(1)).max()
            # pops: sudden bursts at the very top of the band, away from places where the sound itself starts a note
            cut=16000 if sr==48000 else 9000; h=np.abs(hpf(np.pad(x,((0,0),(sr//4,sr//4))),sr,cut)[:,sr//4:-sr//4]).max(0); w=sr//500
            en=np.array([h[i:i+w].max() for i in range(0,n-w,w)]); burst=en.max()/pk
            lastburst=en[int(len(en)*.75):].max()/pk
            if not ok or clip or ends>0 or dc/pk>1e-4 or lastburst>10**(-70/20): bad.append((p,ok,clip,ends,dc/pk,20*np.log10(lastburst)))
            if kind=='masters': rows.append([s,e,n/sr,20*np.log10(pk),20*np.log10(burst+1e-9),20*np.log10(lastburst+1e-9)]); M=x
            else:
                rms=lambda v: 10*np.log10((v**2).mean())
                X=(np.abs(np.fft.rfft(M))**2).sum(0); f=np.fft.rfftfreq(M.shape[1],1/48000)
                side=((M[0]-M[1])/2); mid=M.mean(0)
                rows[-1]+=[10*np.log10(X[f>10900].sum()/X.sum()),10*np.log10((side**2).sum()/(mid**2).sum()), rms(x)-rms(mid[None]), abs(n/sr-M.shape[1]/48000)*1000]
print('%-13s %-9s %5s %6s %9s %8s %8s %8s %8s %6s'%('set','event','sec','peak','top burst','tail bst','>10.9k','side/mid','os level','dt ms'))
for r in rows: print('%-13s %-9s %5.2f %6.1f %9.0f %8.0f %8.0f %8.1f %8.2f %6.2f'%tuple(r))
print('PROBLEMS:',bad or 'none')
def loud(p,t,lo,hi,win=.16):
    x,sr=read(p); m=x.mean(0); i=int((t+.015)*sr); L=int(win*sr); g=m[i:i+L]; w=np.hanning(len(g)); S=np.abs(np.fft.rfft(g*w,1<<17)); f=np.fft.rfftfreq(1<<17,1/sr)
    k=(f>lo)&(f<hi); q=f[k][np.argmax(S[k])]; md=69+12*np.log2(q/440); return '%s%d%+.0fc'%(N[round(md)%12],round(md)//12-1,100*(md-round(md)))
for e,T in (('startup',(.02,.36,1.06,1.42)),('shutdown',(.02,.52,.84,1.42)),('notify',(0,.185,.295))):
    for kind in ('masters','os-format'): print('four',e,kind,[loud(f'{root}/four-notes/{kind}/{e}.wav',t,450,760,.10 if e=='notify' else .24) for t in T])
print('silk notify',[loud(f'{root}/silk/masters/notify.wav',0,430,470),loud(f'{root}/silk/masters/notify.wav',0,500,560),loud(f'{root}/silk/masters/notify.wav',.16,660,730),loud(f'{root}/silk/masters/notify.wav',.16,750,830)])
print('sizes MB', {k:round(sum(os.path.getsize(f'{root}/{s}/{k}/{e}.wav') for s in SETS for e in EV)/1e6,2) for k in ('masters','os-format')})
sys.exit(bool(bad))
