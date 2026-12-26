"""Original foley and short electric-piano cue, in stereo at 48 kHz."""
import numpy as np
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io.wavfile import write
from math import pi
from pathlib import Path
root=Path('.local/stridefilm')
sr=48000
import sys
pico=sys.argv[1]=='pico'
duration=(132 if pico else 288)/24
n=round(duration*sr)
t=np.arange(n,dtype=float)/sr
r=np.random.default_rng(302)
score=np.zeros((n,2))
room=score.copy()
def mix(dst,a,pan=0):
 dst[:,0]+=a*np.sqrt(.5*(1.-pan))
 dst[:,1]+=a*np.sqrt(.5*(1.+pan))
def noise(lo,hi):
 a=sosfilt(butter(2,(lo,hi),'bandpass',fs=sr,output='sos'),r.normal(size=n));return a/np.std(a)
def rise(q,d):
 a=np.minimum(1,np.maximum(0,q/d))
 return a*a*(3-2*a)
def ping(at,hz,a,length=.32,pan=-.3,hardness=.003):
 dt=np.maximum(0,t-at)
 sig=rise(dt,hardness)*np.exp(-4*dt/length)
 mix(room,a*sig*np.sin(2*pi*(hz*dt+.28*sig)),pan)
def servo(a,b,f,pan,volume=.05):
 win=rise(t-a,(b-a)*.34)*rise(b-t,(b-a)*.41)
 rot=np.cumsum(2*pi*f*(.28+.72*win)*(1.+.018*np.sin(t*69)+.007*np.sin(t*212)))/sr
 sig=.50*noise(f*.82,f*4.1)+.33*np.sin(rot)+.15*np.sin(3*rot)+.07*np.sin(7*rot)
 mix(room,win*sig*volume,pan)
def click(a,vol,hz,pan):
 ping(a,hz,vol,.16,pan,.001)
 ping(a+.002,hz*2.61,vol*.39,.28,pan,.0005)
 mix(room,rise(t-a,.0003)*np.exp(-np.maximum(0,t-a)*76)*noise(hz*.8,hz*4.7)*vol,pan)
def key(at,pitch,level,release,pan):
 hz=440*2**((pitch-69)/12)
 dt=np.maximum(0,t-at)
 a=dt*2*pi*hz
 body=np.exp(-dt/release)*np.sin(a+.29*np.exp(-dt*9)*np.sin(2*a))
 decay=np.exp(-dt*4)
 vib=.21*np.sin(2.01*a+.21)*decay+.096*np.sin(3.995*a)*np.exp(-dt*11)
 mix(score,level*rise(dt,.008)*(body+vib),pan)
# A quiet stereo room bed, separate step sounds, and a short resonant pickup on every impact.
for p in [-.8,.84]:mix(room,.0018*noise(69,428)+.0012*noise(520,4600),p)
def contact(at,level,p,wood=1.):
 click(at,level,168*wood,p)
 ping(at+.0002,339*wood,.46*level,.098,p,.0004)
 ping(at+.002,831*wood,.14*level,.08,p,.0004)
 mix(room,noise(1020,6340)*rise(t-at,.0006)*rise(at+.064-t,.056)*.095*level,p)
def mallet(at,midi,level,pan):
 dt=np.maximum(t-at,0)
 hz=440*2**((midi-69)/12)
 sig=.9*np.exp(-dt*8)*np.sin(2*pi*hz*dt)+.22*np.exp(-dt*26)*np.sin(2*pi*3.97*hz*dt)
 mix(score,level*sig*rise(dt,.0023),pan)
def chirp(at,freq1,freq2,level,pan,dur):
 dt=np.maximum(t-at,0)
 fr=np.minimum(1,dt/dur)
 pitch=freq1+(freq2-freq1)*fr
 phase=2*pi*np.cumsum(pitch)/sr
 env=rise(dt,.012)*rise(at+dur-t,.075)
 mix(room,level*env*(np.sin(phase)+.18*np.sin(phase*2.01)),pan)
if pico:
 for i in range(7):
  at=(i*10+1)/24
  side=.22*(-1)**i
  servo(at-.27,at+.028,394+26*i,side,.016)
  contact(at,.054+.004*i,side,.8+.026*i)
  click(at+.032,.011,569,side)
 servo(2.94,3.61,304,.31,.024)
 for at in [3.51,3.81,4.07,4.31,4.59,4.82]:servo(at-.12,at+.11,350,.47,.007)
 servo(4.8,5.29,273,.26,.013)
 chirp(3.39,613,838,.028,.04,.163)
 chirp(3.59,766,1160,.027,.03,.208)
 chirp(4.13,997,731,.02,-.14,.25)
 for i,notes in enumerate([[41,57,60,64],[45,55,60,64],[38,53,57,62],[43,53,59,62],[41,55,57,60],[43,53,57,59],[36,55,60,64]]):
  for j,m in enumerate(notes):key(.017+i*10/12+.013*j,m,.073 if not j else .033,.53,-.42+.25*j)
 for i,m in enumerate([69,72,76,0,74,72,69,0,65,67,69,0,71,69,67,0,72,0,76,0,74,0,71,0,72]):
  if m:mallet(.028+i*5/24,m,.044+.018*(i%4==0),.41*(-1)**i)
else:
 for i in range(12):
  at=(7*i+2.6)/24
  side=.23*(-1)**i
  servo(at-.227,at+.012,301+47*(i%2),side,.0145)
  contact(at,.047,side,1.+.025*(i%3))
  contact(at+.013,.026,-side,.82)
  click(at+.007,.013,602,side)
 servo(3.82,5.78,162,.09,.026)
 servo(4.29,5.18,363,-.24,.013)
 click(5.29,.066,327,-.15)
 click(5.67,.049,504,.17)
 click(5.694,.018,811,.1)
 contact(5.86,.068,0,.77)
 # Outdoors, layer independently detuned motors and broad propeller wash. Blade passage at 3x shaft frequency.
 ready=rise(t-7.415,.86)
 lift=rise(t-8.472,.81)
 coast=rise(t-9.52,.72)
 leave=rise(t-10.39,1.35)
 rpm=ready*(37+64*lift-29*coast+18*leave)
 spread=rise(t-11.05,.95)
 for i,pan in enumerate([-.63,.61,-.31,.27]):
  hz=rpm*(1.0+.011*(i-1.7)+.012*np.sin(t*(7.+i)+i))
  phase=np.cumsum(2*pi*hz)/sr
  pulse=.31*np.sin(phase)+.70*np.sin(3.*phase)+.26*np.sin(6.*phase)+.16*np.sin(9.*phase)+.08*np.sin(14.*phase)
  mix(room,.0158*ready*(1+lift-.56*coast-.71*spread)*pulse,pan)
 for i,pan in enumerate([-.52,.52]):
  wash=.62*noise(91,630)+.34*noise(632,3010)+.13*noise(3430,8107)
  mix(room,.021*ready*(1.0+1.3*lift-.68*coast-.68*spread)*wash,pan)
  mix(room,noise(92,813)*.008*rise(t-6.7,.46),pan)
 click(7.081,.043,171,-.18)
 chirp(7.18,883,881,.023,-.1,.174)
 chirp(7.345,1320,1316,.019,-.1,.15)
 # A measured 103 bpm pulse. The last phrase opens out into the exterior.
 step=7/24
 for i,notes in enumerate([[38,57,60,64],[34,53,57,62],[41,57,60,64],[36,55,59,62],[38,57,60,65],[34,53,57,62],[41,55,60,64]]):
  at=.018+i*step*6
  for j,m in enumerate(notes):
   key(at+.019*j,m,.11 if not j else .038, .79 if i<4 else 1.31,-.36+j*.24)
  key(at+step*3,notes[0]+12,.047,.34,.08)
 for i,m in enumerate([69,0,64,0,72,0,69,0,65,69,0,72,76,0,0,0,72,0,67,0,0,64,67,0,69,0,0,72,0,76,77,0,0,76,0,0,72,0,0,0,0]):
  if m:key(.028+i*step,m,.047,.262 if i<24 else .75,.4*(-1)**i)
 for i in range(21):
  dt=np.maximum(0,t-step*2*i-.014)
  mix(score,.074*rise(dt,.002)*np.exp(-dt*21)*np.sin(2*pi*(52*dt+2.5*(1-np.exp(-dt*40)))))
music=room+score
for ch in [0,1]:
 h=r.normal(size=19600)*np.exp(-t[:19600]*13);h[:887]=0;h*=(.121/np.linalg.norm(h))
 music[:,ch]+=fftconvolve(music[:,ch],h)[:n]
music*= (rise(t,.018)*rise(duration-t,.42))[:,None]
music=.78*np.tanh(music*2.5)
write(root/('pico.wav' if pico else 'stride.wav'),sr,(music*32767).astype(np.int16))
