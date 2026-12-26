"""A two-foot gait. IK holds each planted sole level as the hip transfers weight."""
def body(f):
 alpha=f/20.
 walk=1.-ease(f,54,72)
 travel=min(f,54)+(min(1,max(0,(f-54)/18))-.5*min(1,max(0,(f-54)/18))**2)*18
 rear=133.-3.54*travel
 wave=ease(f,71,87)*(1.-ease(f,112,129))
 c=sin(alpha*2*pi)
 sway=-10*c*walk-4*wave
 # Squat slightly, rock forward with the greeting, and rebound on the last beat.
 h=210.-2.7*cos(4*pi*alpha)*walk+4.1*ease(f,65,77)-7.*ease(f,78,88)*(1.-ease(f,88,97))
 h-=2.8*ease(f,110,119)*(1.-ease(f,119,132))
 roll=.044*c*walk-.064*wave+.021*wave*sin(f*.49)
 pitch=.045*walk+.03*wave
 Q=qx(-pitch)@qz(roll)
 root.location=gl(sway,h,-rear)
 setq(root,Q)
 for n,i in [('L',-1),('R',1)]:
  phase=(alpha+(0 if i==-1 else .5))%1
  lift=(12.1*sin(pi*(phase-.576)/.424)**2 if phase>.576 else 0.)*walk
  extra=70.8*(.288-phase+ease(phase,.576,1.))*walk
  target=gl(i*24-sway,25-h+lift,-8+extra)
  d=Q.inverted()@target-gl(23*i,-102,-8)
  x,y,z=d.x*1000,d.z*1000,-d.y*1000
  lateral=atan2(x,-y)
  reach=min(.99995,hypot(x,y,z)/90)
  bend=2*acos(reach)
  thigh=-atan2(z,hypot(x,y))-bend*.5
  setq(obj[n+'_hipRoll'],qz(lateral))
  setq(obj[n+'_hipPitch'],qx(thigh))
  setq(obj[n+'_knee'],qx(bend))
  ankle=(Q@qz(lateral)@qx(thigh+bend)).inverted()
  setq(obj[n+'_anklePitch'],ankle)
  setq(obj[n+'_ankleRoll'],qz(0))
  greeting=wave if i==1 else 0
  reacharm=.47*i*cos(alpha*2*pi+.21)*walk-.09*wave
  swing=1.16+.06*sin((f-80)*.48)
  setq(obj[n+'_shoulderPitch'],qx(reacharm-1.28*greeting))
  setq(obj[n+'_shoulderRoll'],qz(i*(.19+.087*walk+.14*wave)+swing*greeting))
  setq(obj[n+'_elbow'],qx(-.235-.16*walk-greeting*(1.23+.51*sin(f*.49))))
  setq(obj[n+'_hand'],qz(.28*greeting*sin(f*.48+.6)))
  blink=min([abs(f-t)for t in [17,49,75,119]])
  obj[n+'_eye'].scale.z=max(.075,min(1.,blink*.45))
 return root.location
def shot(f,pos):
 travel=ease(f,-12,144)
 a=-.326+.565*travel
 eye=V((.75*sin(a),-.75*cos(a)+pos.y*.71,.253-.104*travel))
 focus=V((.001,pos.y,.147+.007*travel))
 camera(eye,focus,41.8-1.6*travel,(focus-eye).length-.014,5.6)
