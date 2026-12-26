"""Finish original CG frames with shutter-length velocity blur, optical bloom, a neutral film curve, and fine sensor grain."""
import sys, os, time
from pathlib import Path
import numpy as np
import cv2 as cv
cv.setNumThreads(2)
root=Path('.local/stridefilm')
pico=sys.argv[1]=='pico'
frames=root/('pico' if pico else 'frames')
dst=root/(sys.argv[1]+'-master');dst.mkdir(exist_ok=True)
end=132 if pico else 288
W,H=1280,720
y,x=np.mgrid[:H,:W].astype('float32')
X=(x-W*.5)/W;Y=(y-H*.5)/H
fall=(1.-.218*(X*X+Y*Y))[:,:,None]
def ease(a):a=max(0,min(1,a));return a*a*(3.-2.*a)
def frame(f):
 p=frames/f'{f:04}.png'
 if not p.is_file():
  while not p.is_file():time.sleep(.5)
  time.sleep(.18)
 im=cv.imread(str(p))
 if im is None:
  time.sleep(.4)
  im=cv.imread(str(p))
 if im is None:raise RuntimeError(f'Invalid frame {p}')
 if im.shape[:2]!=(H,W):im=cv.resize(im,(W,H),interpolation=cv.INTER_CUBIC)
 return im
def gray(im):
 return cv.cvtColor(cv.resize(im,(W//3,H//3),interpolation=cv.INTER_AREA),cv.COLOR_BGR2GRAY)
flow=cv.DISOpticalFlow_create(cv.DISOPTICAL_FLOW_PRESET_FAST)
flow.setFinestScale(1)
def shutter(im,prev,now):
 # Integrate a 120-degree shutter using measured per-pixel motion between the 3D renders.
 delta=cv.resize(flow.calc(now,prev,None),(W,H))*3.
 vel=np.clip(delta,-42.,42.)*.132
 left=cv.remap(im,x-vel[:,:,0],y-vel[:,:,1],cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
 right=cv.remap(im,x+vel[:,:,0],y+vel[:,:,1],cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
 return cv.addWeighted(im,.56,cv.addWeighted(left,.5,right,.5,0),.44,0)
def grade(f,im):
 rng=np.random.default_rng(f+49)
 rgb=im.astype('float32')
 # A small halo at the edge of bright speculars, never added to darker values.
 glint=np.maximum(0,cv.resize(rgb,(W//4,H//4))-192)
 rgb+=cv.resize(cv.GaussianBlur(glint,(0,0),3.1),(W,H))*.159
 if pico:
  luma=cv.cvtColor(rgb,cv.COLOR_BGR2GRAY)[:,:,None]
  rgb=(rgb-luma)*.88+luma
  rgb=rgb*np.array([1.035,1.,.974],np.float32)
 else:
  rgb=(rgb-60)*1.047+59
  if f>=169:rgb=rgb*np.array([1.,1.008,1.009],np.float32)
 rgb*=fall
 rgb+=np.array([3.2,2.6,2.],np.float32)
 rgb+=rng.normal(0,1.01,(H,W,1)).astype('float32')
 if f>end-7:rgb*=1.-.79*ease((f-end+7)/8)
 return np.clip(rgb,0,255).astype('uint8')
prev=None
for f in range(int(os.getenv('START',1)),end+1):
 im=frame(f)
 now=gray(im)
 if prev is not None and (pico or f not in [85,169]):im=shutter(im,prev,now)
 rgb=grade(f,im)
 cv.imwrite(str(dst/f'{f:04}.jpg'),rgb,[cv.IMWRITE_JPEG_QUALITY,97,cv.IMWRITE_JPEG_SAMPLING_FACTOR,cv.IMWRITE_JPEG_SAMPLING_FACTOR_444])
 prev=now
 if not f%12:print(f,flush=True)
