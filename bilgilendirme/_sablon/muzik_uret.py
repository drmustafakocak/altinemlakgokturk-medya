import numpy as np, wave, sys
SR=44100; BPM=118; beat=60/BPM; bar=4*beat
dur=float(sys.argv[1]) if len(sys.argv)>1 else 64
N=int(SR*dur); out=np.zeros((N,2))
rng=np.random.default_rng(7)
def add(sig,t,pan=0.0,g=1.0):
    i=int(t*SR); j=min(N,i+len(sig))
    if i>=N: return
    s=sig[:j-i]*g
    out[i:j,0]+=s*np.sqrt(0.5*(1-pan)); out[i:j,1]+=s*np.sqrt(0.5*(1+pan))
def env(n,a,d):
    t=np.arange(n)/SR; e=np.minimum(1,t/max(a,1e-4))*np.exp(-t/d); return e
def kick():
    n=int(0.35*SR); t=np.arange(n)/SR; f=48+90*np.exp(-t*30)
    ph=2*np.pi*np.cumsum(f)/SR; return np.sin(ph)*np.exp(-t*7)
def hat(o=False):
    n=int((0.12 if o else 0.04)*SR); x=rng.standard_normal(n)
    x=np.diff(np.concatenate([[0],x])); return x*env(n,0.001,0.05 if o else 0.012)*0.35
def clap():
    n=int(0.2*SR); x=rng.standard_normal(n); x=np.convolve(x,[1,-0.6],'same')
    e=np.zeros(n)
    for k in (0,0.01,0.02): e+=np.exp(-np.maximum(0,np.arange(n)/SR-k)*60)*(np.arange(n)/SR>=k)
    return x*e*0.25
def note(m): return 440*2**((m-69)/12)
def saw(f,n,det=0.0):
    t=np.arange(n)/SR; s=0
    for d in (-det,0,det):
        ph=(t*f*(1+d))%1; s=s+(2*ph-1)
    return s/3
def lp(x,a):
    y=np.empty_like(x); acc=0.0
    for i,v in enumerate(x): acc+=a*(v-acc); y[i]=acc
    return y
# Akorlar: Am - F - C - G (vi-IV-I-V), A minör tonda ama aydınlık
prog=[(57,[57,60,64]),(53,[53,57,60]),(48,[48,52,55,60]),(55,[55,59,62])]
bars=int(dur/bar)+1
for b in range(bars):
    t0=b*bar; root,ch=prog[b%4]
    intro = b<2; outro = t0>dur-2*bar
    # pad
    n=int(bar*SR)
    pad=sum(saw(note(m+12),n,0.004) for m in ch)/len(ch)
    pad=lp(pad,0.06)*np.minimum(1,np.arange(n)/(0.25*SR))*np.minimum(1,(n-np.arange(n))/(0.2*SR))
    add(pad,t0,0,0.22)
    # bas: sekizlik
    for k in range(8):
        nn=int(beat/2*SR*0.9); f=note(root-12)
        s=np.sin(2*np.pi*f*np.arange(nn)/SR)+0.3*saw(f,nn)
        add(lp(s,0.15)*env(nn,0.005,0.18),t0+k*beat/2,0,0.32 if not intro else 0.15)
    # pluck arpej: onaltılık
    arp=[ch[i%len(ch)]+24 for i in (0,1,2,1,0,2,1,2)]
    for k in range(16):
        nn=int(0.22*SR); m=arp[k%8]
        s=lp(saw(note(m),nn,0.002),0.25)*env(nn,0.002,0.07)
        add(s,t0+k*beat/4,0.35 if k%2 else -0.35,0.10)
    if not intro:
        for k in range(4): add(kick(),t0+k*beat,0,0.55)
        for k in (1,3): add(clap(),t0+k*beat,0.1,0.3)
        for k in range(8): add(hat(k%2==1),t0+k*beat/2,0.3,0.12)
# basit yankı
d=int(beat*0.75*SR); ech=np.zeros_like(out); ech[d:]=out[:-d]*0.18; out+=ech
out/=np.max(np.abs(out))*1.12
# giriş/çıkış fade
fi=int(1.0*SR); fo=int(2.5*SR)
out[:fi]*=np.linspace(0,1,fi)[:,None]; out[-fo:]*=np.linspace(1,0,fo)[:,None]
w=wave.open(sys.argv[2],'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((out*32767).astype('<i2').tobytes()); w.close()
