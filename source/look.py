"""Draws the frequency picture and waveform of sound files: python3 look.py out.png a.wav b.wav ... (needs Pillow)"""
import sys,wave,struct,os
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from dsp import momentary,true_peak,kweight,filt,hp
FT=ImageFont.load_default(15)
def read(p):
    with open(p,'rb') as f: b=f.read()
    ch,sr=struct.unpack('<HI',b[22:28]); bits=struct.unpack('<H',b[34:36])[0]; n=struct.unpack('<I',b[40:44])[0]; d=b[44:44+n]
    if bits==16: v=np.frombuffer(d,'<i2')/32768
    else:
        a=np.frombuffer(d,np.uint8).reshape(-1,3); v=(a[:,0].astype(np.int32)|(a[:,1].astype(np.int32)<<8)|(a[:,2].astype(np.int32)<<16)); v=np.where(v>=1<<23,v-(1<<24),v)/(1<<23)
    return v.reshape(-1,ch).T,sr
STOPS=[(0,(4,8,26)),(.35,(16,50,140)),(.6,(34,133,230)),(.8,(92,230,247)),(1,(255,255,255))]
def cmap(v):
    v=np.clip(v,0,1); xs=[s[0] for s in STOPS]; return np.stack([np.interp(v,xs,[s[1][k] for s in STOPS]) for k in range(3)],-1).astype(np.uint8)
def logspec(x,sr,W,H,fmin=50,fmax=16000,win=4096,rng=75,tilt=3.0,ref=None):
    m=x if x.ndim==1 else None
    chs=[x] if x.ndim==1 else list(x)
    n=len(chs[0]); cent=np.linspace(0,n-1,W).astype(int); w=np.hanning(win); N=win*4
    f=np.geomspace(fmax,fmin,H); P=0
    for c in chs:
        pad=np.pad(c,(win//2,win//2)); fr=np.stack([pad[i:i+win]*w for i in cent]); S=np.abs(np.fft.rfft(fr,N,axis=1))**2
        fb=f*N/sr; out=np.empty((H,W))
        edges=np.geomspace(fmax*(fmax/fmin)**(.5/H),fmin/(fmax/fmin)**(.5/H),H+1)*N/sr
        for r in range(H):
            hi,lo=edges[r],edges[r+1]
            if hi-lo<1.5: i=min(int(fb[r]),S.shape[1]-2); q=fb[r]-i; out[r]=S[:,i]*(1-q)+S[:,i+1]*q
            elif lo>=S.shape[1]-1: out[r]=0
            else: out[r]=S[:,int(lo):int(np.ceil(hi))].max(1)
        P=P+out
    D=10*np.log10(P+1e-14)+tilt*np.log2(f/1000)[:,None]
    ref=D.max() if ref is None else ref
    return np.clip((D-ref)/rng+1,0,1)
def card(p,W=620,H=300,wave=70):
    x,sr=read(p); win=4096 if x.shape[1]/sr>.6 else 1024
    if sr<40000: win//=2
    im=Image.fromarray(cmap(logspec(x,sr,W,H,win=win,fmax=min(16000,sr*.49))))
    c=Image.new('RGB',(W,H+wave+22),(4,8,26)); c.paste(im,(0,22)); d=ImageDraw.Draw(c)
    e=np.array_split(np.abs(x).max(0),W) if x.shape[1]>W else []
    pk=max(np.abs(x).max(),1e-9)
    for i,q in enumerate(e):
        h=q.max()/pk*wave/2; d.line([(i,H+22+wave/2-h),(i,H+22+wave/2+h)],fill=(92,180,240))
    fmx=min(16000,sr*.49)
    for f in (100,200,500,1000,2000,5000,10000):
        y=22+np.log(fmx/f)/np.log(fmx/50)*H
        if y>22: d.line([(0,y),(8,y)],fill=(255,255,255)); d.text((10,y-9),str(f),font=FT,fill=(200,210,230))
    d.text((6,2),'/'.join(p.split('/')[-3:])+'  %.2fs'%(x.shape[1]/sr),font=FT,fill=(255,255,255)); return c
if __name__=='__main__':
    out=sys.argv[1]; ps=sys.argv[2:]; cs=[card(p) for p in ps]; cols=2 if len(cs)>1 else 1
    w,h=cs[0].size; R=-(-len(cs)//cols); S=Image.new('RGB',(cols*(w+8),R*(h+8)),(60,60,60))
    for i,c in enumerate(cs): S.paste(c,((i%cols)*(w+8),(i//cols)*(h+8)))
    S.save(out)
