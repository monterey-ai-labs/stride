# Render with Blender 5.3. Keep source models and plates in the private working directory.
import bpy as b, os, time, json
from pathlib import Path
from math import pi,sin,cos,sqrt
from mathutils import Vector as V,Quaternion
base=Path('.local/stridefilm').resolve()
os.chdir(base)
b.ops.wm.read_factory_settings(use_empty=True)
S=b.context.scene
r=S.render
opts=os.environ
fps=24
width=int(opts.get("W",1280))
mode=opts.get('SHOT','a')
out=Path(opts.get('OUT','frames'))
out.mkdir(exist_ok=True)
S.render.engine='CYCLES'
p=b.context.preferences.addons['cycles'].preferences
p.compute_device_type="METAL";p.refresh_devices()
for d in p.devices:d.use=d.type=='METAL'
S.cycles.device='GPU'
S.cycles.samples=int(opts.get("SPP",5))
S.cycles.use_adaptive_sampling=False
S.cycles.use_denoising=True
S.cycles.denoiser='OPENIMAGEDENOISE'
S.cycles.max_bounces=3;S.cycles.diffuse_bounces=1;S.cycles.glossy_bounces=2;S.cycles.transparent_max_bounces=4
S.cycles.sample_clamp_indirect=4.
S.cycles.blur_glossy=1.3
r.resolution_x=width;r.resolution_y=int(width*9/16);r.resolution_percentage=100
r.image_settings.file_format='PNG'
r.image_settings.color_mode='RGBA'
r.image_settings.color_depth='8'
r.image_settings.compression=10
r.use_persistent_data=True
r.film_transparent=False
r.fps=fps
S.view_settings.view_transform='AgX'
S.view_settings.look='AgX - Medium High Contrast'
S.view_settings.exposure=-.15
S.world=b.data.worlds.new('Environment')
S.world.use_nodes=True
S.world.node_tree.nodes.clear()
def node(t,n):return t.node_tree.nodes.new('ShaderNode'+n)
def connect(t,a,x,c,y):t.node_tree.links.new(a.outputs[x],c.inputs[y])
def make(name,color,rough=.4,metal=.0,e=0):
 m=b.data.materials.new(name);m.use_nodes=True
 sh=m.node_tree.nodes['Principled BSDF'];sh.inputs['Base Color'].default_value=(*color,1)
 sh.inputs['Metallic'].default_value=metal;sh.inputs['Roughness'].default_value=rough
 if e:
  sh.inputs['Emission Color'].default_value=(*color,1)
  sh.inputs['Emission Strength'].default_value=e
 return m
def rough(m,scale,amount=.14,dist=.0002):
 tex=node(m,'TexNoise');tex.inputs['Scale'].default_value=scale;tex.inputs['Detail'].default_value=3.0
 uv=node(m,'TexCoord');connect(m,uv,'Object',tex,'Vector')
 bump=node(m,'Bump');bump.inputs['Strength'].default_value=amount;bump.inputs['Distance'].default_value=dist
 connect(m,tex,'Fac',bump,'Height');connect(m,bump,'Normal',m.node_tree.nodes['Principled BSDF'],'Normal')
def empty(n):
 o=b.data.objects.new(n,None);S.collection.objects.link(o);return o
def apply(o,m=None,parent=None):
 if m:o.data.materials.append(m)
 if parent:o.parent=parent
 return o
def cube(pos,dim,m=None,parent=None,bevel=0):
 b.ops.mesh.primitive_cube_add(size=1,location=pos)
 o=b.context.object;o.dimensions=dim
 if bevel:
  b.ops.object.transform_apply(location=False,rotation=False,scale=True)
  mod=o.modifiers.new('radius','BEVEL');mod.width=bevel;mod.segments=3
 return apply(o,m,parent)
def cyl(pos,r,h,m=None,parent=None,n=64,bevel=.00025):
 b.ops.mesh.primitive_cylinder_add(vertices=n,radius=r,depth=h,location=pos)
 o=b.context.object
 if bevel:
  mod=o.modifiers.new('rolled edge','BEVEL');mod.width=bevel;mod.segments=3
 for v in o.data.polygons:v.use_smooth=len(v.vertices)<5
 return apply(o,m,parent)
def ball(pos,dim,m=None,parent=None):
 b.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,radius=1,location=pos)
 o=b.context.object;o.scale=dim
 for v in o.data.polygons:v.use_smooth=True
 return apply(o,m,parent)
def aim(o,t):
 o.rotation_euler=(V(t)-o.location).to_track_quat('-Z','Y').to_euler()
def light(pos,target,energy,color,w,h=None,kind='AREA'):
 l=b.data.lights.new('practical',kind);l.energy=energy;l.color=color
 if kind=='AREA':
  l.shape='RECTANGLE';l.size=w;l.size_y=h or w
 else:l.shadow_soft_size=w
 o=b.data.objects.new('light',l);S.collection.objects.link(o)
 o.location=pos;aim(o,target);return o
def ease(t,a=0,c=1):
 t=max(0,min(1,(t-a)/(c-a)));return t*t*t*(10+t*(6*t-15))
def mix(a,c,t):return a+(c-a)*t
tone=(.94,.97,1.)
world=S.world
t=node(world,'TexEnvironment');t.image=b.data.images.load(str(base/('lakeside_sunrise.hdr' if mode=='c' else 'lythwood_lounge.hdr' if mode=='p' else 'art_studio.hdr')))
bg=node(world,'Background');connect(world,t,0,bg,0);bg.inputs[1].default_value=.125
connect(world,bg,0,node(world,'OutputWorld'),0)
b.ops.object.camera_add()
cam=b.context.object
S.camera=cam
cam.data.clip_start=.003
cam.data.lens=43
cam.data.sensor_width=36
cam.data.dof.use_dof=False
def camera(pos,target,lens,dof=0,ap=4):
 cam.location=pos;aim(cam,target);cam.data.lens=lens
 cam.data.dof.use_dof=dof>0
 if dof:
  cam.data.dof.focus_distance=dof
  cam.data.dof.aperture_fstop=ap
  cam.data.dof.aperture_blades=8
from math import atan2,acos,hypot
def script(name):
 path=base/'../../tools/stridefilm'/f'{name}.py'
 exec(compile(path.read_text(),name+'.py','exec'),globals())
script('stage')
def gl(x,y,z):return V((x,-z,y))*.001
def qx(a):return Quaternion((1,0,0),a)
def qy(a):return Quaternion((0,0,1),a)
def qz(a):return Quaternion((0,-1,0),a)
def setq(o,q):o.rotation_mode='QUATERNION';o.rotation_quaternion=q
names=[('LF',-1,-1),('RF',1,-1),('LR',-1,1),('RR',1,1)]
root=empty('Pivot')
b.ops.import_scene.gltf(filepath=str(base/('pico.glb' if mode=='p' else 'phone.glb')))
for o in b.context.selected_objects:
 if o.parent is None:o.parent=root
b.context.view_layer.update()
obj=b.data.objects
if 'DroneGroup' in obj:
 for part in obj['DroneGroup'].children_recursive:
  part.hide_render=mode!='c'
if opts.get('INSPECT'):
 for o in obj:
  if o.type=='EMPTY' or 'rotor' in o.name:print('PART',o.name,o.parent and o.parent.name,[tuple(round(i,4)for i in v)for v in [o.location,o.scale,o.matrix_local.to_euler(),o.matrix_world.translation]])
 for m in b.data.materials:print('MAT',m.name)
def leg(n,y,a,beta,flat=None):
 setq(obj[n+'_yaw'],qy(y))
 setq(obj[n+'_hip'],qz(a))
 setq(obj[n+'_knee'],qz(beta))
 setq(obj[n+'_ankle'],qz(-a-beta) if flat is None else flat)
def solve(x,y,z,lateral):
 d=max(.02,hypot(x,z))
 r=sqrt(max(.01,d*d-lateral*lateral))
 yaw=atan2(lateral,r)-atan2(z,x)
 beta=-acos(min(.9999,max(-.9999,(r*r+y*y-31*31-39*39)/(2*31*39))))
 a=atan2(y,r)-atan2(39*sin(beta),31+39*cos(beta))
 return yaw,a,beta
def body(f):
 # In world space, two diagonal feet maintain a fixed contact patch while the other pair clears the wood.
 count=0.5+min(84,f)/14
 stride=44
 height=43.4
 if f<=84:
  yoff=(f-84)*stride/14
  strength=1.-ease(f,71,84)
  height+=1.86*sin(4*pi*count)*strength
  sway=1.7*cos(2*pi*count)*strength
  root.location=gl(sway,height,-yoff)
  pitch=0
  for n,i,j in names:
   phase=(count+(i*j+1)*.25)%1
   swing=ease(phase,.575,1.)
   alt=13.7*sin(pi*(phase-.575)/.425)**2 if phase>.575 else 0.
   extra=stride*(phase-.2875-swing)*strength
   leg(n,*solve(i*33-sway,-height+18+alt*strength,j*11+extra,-i*j*9))
  return root.location
 if f<=168:
  # Initial lift rocks the phone onto its rear legs, then the top pair tucks away.
  k=ease(f,92,145)
  pitch=k*1.27+.037*sin((f-139)*.45)*ease(f,129,140)*(1.-ease(f,140,155))
  si,co=sin(pitch),cos(pitch)
  height=max(82*si+7*co,43.4+37*k)
  offset=11-58*k
  centerz=62-51*co+13*si-offset
  root.location=gl(0,height,centerz);setq(root,qx(pitch))
  for n,i,j in names:
   if j==1:
    dy=18-height+51*si+13*(co-1)
    yaw,a,beta=solve(33*i,dy*co+offset*si,offset*co-dy*si,-i*j*9)
    flat=(qx(pitch)@qy(yaw)@qz(a+beta)).inverted()@qy(yaw)
    leg(n,yaw,a,beta,flat)
   else:
    yaw,a,beta=solve(33*i,-25.4,-11,-i*j*9)
    # Leading feet push up before swivelling into the underside.
    swing=ease(f,109,136)
    tuck=ease(f,107,124)
    target=-pi/2
    yaw2=target+round((yaw-target)/(2*pi))*2*pi
    leg(n,mix(yaw,yaw2,swing),mix(a-.59*ease(f,92,111),0,tuck),mix(beta+.44*ease(f,93,110),-pi,tuck))
  return root.location
 return flight(f)
def shot(f,pos):
 if f<=84:
  u=ease(f,-10,105)
  a=.84+.98*u
  d=.39+.074*u
  focus=V((0,pos.y+.007,.039))
  eye=focus+V((d*sin(a),d*cos(a),.048+.176*u))
  camera(eye,focus,47,(eye-focus).length-.022,8.6)
 elif f<=168:
  u=ease(f,68,192)
  eye=V((.284-.554*u,-.40-.07*u,.257-.142*u))
  aimpoint=pos+V((0.,0.,-.006))
  camera(eye,aimpoint,40.-.5*u,(eye-aimpoint).length-.014,5.7)
 else:flightshot(f,pos)
def frame(f):
 S.frame_set(f)
 pos=body(f)
 shot(f,pos)
 b.context.view_layer.update()
 (out/f'{f:04}.json').write_text(json.dumps({'eye':list(cam.location),'pos':list(pos),'focal':cam.data.lens}))
 r.filepath=str(out/f'{f:04}.png')
 ts=time.time()
 b.ops.render.render(write_still=True)
 print('FRAME',mode,f,round(time.time()-ts,3),flush=True)
if mode=='c':script('flight')
if mode=='p':script('pico')
for item in opts.get('FRAMES','').split(','):
 if not item: continue
 if '-'in item:
  a,c=map(int,item.split('-'))
  for f in range(a,c+1):frame(f)
 else:frame(int(item))
