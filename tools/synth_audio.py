# Synthesizes all original audio for Dragon Fortune. Output: public/assets/audio/*.mp3
import numpy as np, wave, subprocess, os
SR=44100; OUT='public/assets/audio'; rng=np.random.default_rng(7)
def t(d): return np.arange(int(SR*d))/SR
def env(n,a=0.005,r=0.2,total=None):
    x=np.ones(n); A=int(a*SR); x[:A]=np.linspace(0,1,A) if A else 1
    R=min(int(r*SR),n); x[-R:]*=np.linspace(1,0,R)**2; return x
def pluck(f,d,bright=0.5,decay=0.996):
    N=int(SR/f); buf=rng.uniform(-1,1,N); out=np.zeros(int(SR*d))
    for i in range(len(out)):
        out[i]=buf[i%N]; buf[i%N]=decay*(bright*buf[i%N]+(1-bright)*buf[(i+1)%N]) if True else 0
    return out
def pluck_fast(f,d,decay=3.0):
    tt=t(d); s=np.zeros_like(tt)
    for k,a in enumerate([1,.5,.3,.18,.1,.06]):
        s+=a*np.sin(2*np.pi*f*(k+1)*tt)*np.exp(-tt*decay*(1+k*0.7))
    return s*np.minimum(1,tt*400)
def bell(f,d,decay=2.5):
    tt=t(d); s=0
    for r,a in [(1,1),(2.76,.5),(5.4,.25),(8.9,.12)]: s=s+a*np.sin(2*np.pi*f*r*tt)*np.exp(-tt*decay*r**0.5)
    return s*np.minimum(1,tt*800)
def gong(d=3,f=90):
    tt=t(d); s=0
    for r,a in [(1,1),(1.48,.7),(2.1,.5),(2.9,.4),(3.6,.3),(4.9,.2)]:
        s=s+a*np.sin(2*np.pi*f*r*tt+2*np.sin(2*np.pi*3*tt))*np.exp(-tt*(0.8+r*0.3))
    return s*np.minimum(1,tt*200)
def noise(d): return rng.uniform(-1,1,int(SR*d))
def lp(x,a=0.1):
    y=np.zeros_like(x); acc=0
    from itertools import accumulate
    # one-pole via scipy-free loop vectorized-ish
    for i in range(len(x)): acc+=a*(x[i]-acc); y[i]=acc
    return y
def drum(d=0.4,f0=120,f1=45):
    tt=t(d); f=f1+(f0-f1)*np.exp(-tt*25); ph=2*np.pi*np.cumsum(f)/SR
    return np.sin(ph)*np.exp(-tt*9)
def snap(d=0.12):
    return noise(d)*np.exp(-t(d)*45)
def norm(x,peak=0.9): m=np.abs(x).max() or 1; return x/m*peak
def mix(total,parts):
    out=np.zeros(int(SR*total))
    for start,sig,g in parts:
        i=int(start*SR); n=min(len(sig),len(out)-i)
        if n>0: out[i:i+n]+=sig[:n]*g
    return out
def save(name,x,stereo=False,br='96k'):
    x=np.clip(x,-1,1); pcm=(x*32767).astype(np.int16)
    p=f'/tmp/{name}.wav'
    with wave.open(p,'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',p,'-codec:a','libmp3lame','-b:a',br,f'{OUT}/{name}.mp3'],check=True)
    if name in ('music','reel_loop'): subprocess.run(['ffmpeg','-y','-loglevel','error','-i',p,'-codec:a','libvorbis','-q:a','4',f'{OUT}/{name}.ogg'],check=True)
# pentatonic: D major pentatonic-ish (gong mode) D E F# A B
def nf(m): return 440*2**((m-69)/12)
PENT=[62,64,66,69,71,74,76,78,81,83]
# ---------- music loop: 16 bars @ 112bpm-ish, 8.57s *2 ----------
bpm=108; beat=60/bpm; bars=8; L=bars*4*beat
parts=[]
mel=[7,6,5,3, 4,3,2,0, 2,3,5,6, 7,8,7,5, 5,6,7,9, 8,7,5,4, 3,2,3,5, 4,3,2,0]
for i,n in enumerate(mel):
    parts.append((i*beat,pluck_fast(nf(PENT[n]),beat*1.6,decay=4),0.35))
    if i%2==0: parts.append((i*beat+beat*0.5,pluck_fast(nf(PENT[n]+12),beat*0.8,decay=7),0.12))
bass=[0,0,3,3,1,1,4,4]
for b,n in enumerate(bass):
    for k in range(2): parts.append(((b*4+k*2)*beat,pluck_fast(nf(PENT[n]-24),beat*2.2,decay=2),0.45))
for i in range(bars*4):
    parts.append((i*beat,drum(0.35,110,50),0.5 if i%2==0 else 0.25))
    parts.append((i*beat+beat/2,snap(0.06),0.06))
    if i%8==7: parts.append((i*beat+beat*0.75,drum(0.2,200,90),0.3))
for b in range(bars):
    parts.append((b*4*beat,bell(nf(86),1.5,3),0.05))
music=mix(L,parts)
# pad
tt=t(L); pad=0
for m in [50,57,62,66]: pad=pad+np.sin(2*np.pi*nf(m)*tt)*(0.6+0.4*np.sin(2*np.pi*tt/L*2))
music+=pad*0.035
# seamless-ish: crossfade tail
save('music',norm(music,0.7),br='112k')
# ---------- SFX ----------
# spin press: whoosh up + click
d=0.45; tt=t(d); f=300+1500*tt/d; ws=np.sin(2*np.pi*np.cumsum(f)/SR)*0.2+lp(noise(d),0.2)*0.8
save('spin',norm(ws*env(len(tt),0.01,0.25)+mix(d,[(0,bell(1200,0.2,20),0.4)]),0.8))
# reel loop: rhythmic ticks 1s seamless
d=1.0; parts=[(i*0.0625,snap(0.03)*0.6+pluck_fast(900,0.03,40)*0.2,1) for i in range(16)]
rl=mix(d,[(a,b,c) for a,b,c in [(i*0.0625,np.concatenate([snap(0.03)*0.6]),1) for i in range(16)]])+lp(noise(d),0.05)*0.25; save('reel_loop',norm(rl,0.5))
# reel stop: thunk
save('reel_stop',norm(mix(0.25,[(0,drum(0.25,180,60),1),(0,snap(0.05),0.5)]),0.85))
# coin land: metallic ding
save('coin_land',norm(mix(0.6,[(0,bell(1568,0.6,6),1),(0,bell(2093,0.5,7),0.5),(0,snap(0.02),0.3)]),0.8))
# coin collect: quick upward pling
save('coin_collect',norm(mix(0.35,[(0,bell(1760,0.3,9),1),(0.05,bell(2349,0.3,9),0.8)]),0.8))
# small win: 3-note arpeggio
save('win_small',norm(mix(0.9,[(i*0.09,pluck_fast(nf(PENT[5+i]),0.6,5),1) for i in range(4)]),0.8))
# big win: arpeggio run + gong + bells
parts=[(i*0.07,pluck_fast(nf(PENT[i%10]+(12 if i>=10 else 0)),0.7,4),0.8) for i in range(16)]
parts+= [(0,gong(2.5,110),0.6)]+[(1.1+j*0.15,bell(nf(86+[0,4,7,12][j%4]),0.8,4),0.5) for j in range(8)]
save('win_big',norm(mix(3.0,parts),0.9))
# jackpot fanfare: big gong, brass-ish chords, coin shimmer
def brass(f,d):
    tt=t(d); s=0
    for k in range(1,9): s=s+np.sin(2*np.pi*f*k*tt+0.3*np.sin(2*np.pi*5*tt))/k**0.9
    return s*np.minimum(1,tt*20)*np.exp(-tt*0.6)
chords=[[62,66,69],[64,67,71],[66,69,74],[69,74,78]]
parts=[(0,gong(4,80),1.0),(0,drum(0.6,90,40),1)]
for i,c in enumerate(chords):
    for m in c: parts.append((0.4+i*0.45,brass(nf(m),1.4 if i<3 else 2.5),0.25))
    parts.append((0.4+i*0.45,drum(0.4,130,55),0.7))
for j in range(30): parts.append((2.0+j*0.06,bell(rng.uniform(1800,3800),0.4,10),0.18))
save('jackpot',norm(mix(5.0,parts),0.92),br='128k')
# bonus trigger: rising pentatonic sweep + gong hit
parts=[(i*0.05,pluck_fast(nf(PENT[i%10]+12*(i//10)),0.5,6),0.7) for i in range(20)]+[(1.0,gong(2,120),0.9),(1.0,drum(0.5,100,45),1)]
save('bonus_trigger',norm(mix(3.0,parts),0.9))
# lightning: crackle burst
d=0.8; n=noise(d); crack=np.zeros_like(n)
for k in range(14):
    s=int(rng.uniform(0,0.45)*SR); L2=int(rng.uniform(0.01,0.05)*SR); crack[s:s+L2]+=n[s:s+L2]*rng.uniform(0.4,1)
crack+=lp(noise(d),0.03)*3*np.exp(-t(d)*4)
save('lightning',norm(crack*env(len(crack),0.001,0.3),0.8))
print('ok')
