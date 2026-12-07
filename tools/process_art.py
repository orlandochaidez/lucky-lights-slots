# Processes generated art in ./art into compressed webp assets in ./public/assets
import numpy as np, os, colorsys
from PIL import Image
A='art'; O='public/assets'; os.makedirs(O,exist_ok=True)
def trim(im):
    a=np.array(im)[:,:,3]; ys,xs=np.where(a>16)
    return im.crop((xs.min(),ys.min(),xs.max()+1,ys.max()+1))
def fit(im,mx):
    w,h=im.size; s=mx/max(w,h); return im.resize((max(1,round(w*s)),max(1,round(h*s))),Image.LANCZOS)
def save(im,name,q=85): im.save(f'{O}/{name}.webp','WEBP',quality=q,method=6)
def L(n): return Image.open(f'{A}/{n}').convert('RGBA')
# background
bg=Image.open(f'{A}/df_bg.png').convert('RGB'); bg=bg.resize((1080,1935),Image.LANCZOS).crop((0,8,1080,1928)); bg.save(f'{O}/bg.webp','WEBP',quality=78,method=6)
save(fit(trim(L('df_logo.png')),900),'logo')
save(fit(trim(L('df_frame.png')),1060),'frame')
for s in ['dragon','envelope','ingot','koi','lantern','wild']:
    save(fit(trim(L(f'df_sym_{s}.png')),240),f'sym_{s}')
# ranks split by alpha column projection
r=trim(L('df_sym_ranks.png')); a=np.array(r)[:,:,3]>16; col=a.any(0)
segs=[];inside=False
for x,v in enumerate(col):
    if v and not inside: st=x;inside=True
    if not v and inside: segs.append((st,x));inside=False
if inside: segs.append((st,len(col)))
segs=[s for s in segs if s[1]-s[0]>15]
# merge "1" and "0" of 10 if 6 segs
while len(segs)>5:
    gaps=[segs[i+1][0]-segs[i][1] for i in range(len(segs)-1)]; i=int(np.argmin(gaps)); segs[i:i+2]=[(segs[i][0],segs[i+1][1])]
print('rank segs',segs)
for name,(x0,x1) in zip(['A','K','Q','J','10'],segs):
    save(fit(trim(r.crop((x0,0,x1,r.size[1]))),220),f'sym_{name}')
# coin + jackpot variants (hue shift whole coin)
coin=fit(trim(L('df_coin.png')),240); save(coin,'coin')
def hue_shift(im,target_h,mask_fn=None,sat=1.2):
    arr=np.array(im).astype(np.float32)/255; rgb=arr[:,:,:3]
    mx=rgb.max(2); mn=rgb.min(2); d=mx-mn+1e-6
    r_,g_,b_=rgb[:,:,0],rgb[:,:,1],rgb[:,:,2]
    h=np.where(mx==r_,((g_-b_)/d)%6,np.where(mx==g_,(b_-r_)/d+2,(r_-g_)/d+4))/6
    s=np.where(mx>0,d/(mx+1e-6),0); v=mx
    m=np.ones_like(h,bool) if mask_fn is None else mask_fn(h,s,v)
    h2=np.where(m,target_h,h); s2=np.where(m,np.clip(s*sat,0,1),s)
    i=np.floor(h2*6)%6; f=h2*6-np.floor(h2*6); p=v*(1-s2); q=v*(1-f*s2); t=v*(1-(1-f)*s2)
    out=np.zeros_like(rgb)
    for k,(R,G,B) in enumerate([(v,t,p),(q,v,p),(p,v,t),(p,q,v),(t,p,v),(v,p,q)]):
        sel=i==k; out[sel,0]=R[sel]; out[sel,1]=G[sel]; out[sel,2]=B[sel]
    arr[:,:,:3]=out; return Image.fromarray((arr*255).clip(0,255).astype(np.uint8))
for n,hh in [('grand',0.0),('major',0.78),('minor',0.6),('mini',0.36)]:
    save(hue_shift(coin,hh,sat=1.1),f'coin_{n}')
# plaques: shift only the red lacquer
pl=fit(trim(L('df_plaque.png')),600); save(pl,'plaque_grand')
redmask=lambda h,s,v:((h<0.04)|(h>0.93))&(s>0.45)
for n,hh in [('major',0.78),('minor',0.6),('mini',0.36)]:
    save(hue_shift(pl,hh,redmask,1.0),f'plaque_{n}')
# spin: key magenta
sp=Image.open(f'{A}/df_spin.png').convert('RGBA'); arr=np.array(sp).astype(int)
r_,g_,b_=arr[:,:,0],arr[:,:,1],arr[:,:,2]
mag=(r_>150)&(b_>150)&(g_<120)&(abs(r_-b_)<90)
arr[:,:,3]=np.where(mag,0,255)
# soften fringe: pixels with partial magenta tint
fr=(r_>110)&(b_>110)&(g_<90)&~mag; arr[:,:,3]=np.where(fr,90,arr[:,:,3])
sp=Image.fromarray(arr.astype(np.uint8)); save(fit(trim(sp),380),'spin')
