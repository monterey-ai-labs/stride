"""Stride + Pico mechanical studies. Millimetres, screen in XY, top +Y, screen facing +Z.
Run with Python 3.12 + cadquery 2.6.1. Exports real analytic B-reps and per-part meshes.
References: Apple drawing 2026 sheet 1 and component sources in each engineering note.
"""
from pathlib import Path
from math import cos, sin, radians, degrees, atan2, hypot, dist
from itertools import product, combinations
from zipfile import ZipFile, ZIP_DEFLATED
import json
import cadquery as cq

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / '.local' / 'phone-cad'
OUT.mkdir(exist_ok=True, parents=True)
ASSETS = ROOT / 'public' / 'assets'
phone_w, phone_h, depth = 76.73, 159.86, 8.25
W,H,T = 81,164,11.5
sxsy = list(product((-1,1), repeat=2))
mounts = [(25*x,24*y) for x,y in sxsy]
pivot = [(29*x,35*y) for x,y in sxsy]
motor = [(125*x,108*y) for x,y in sxsy]
rotor_radius = 63.5
span = dist(pivot[0],motor[0])
def plate(w,l,t,r,x=0,y=0,z=0):
    p=cq.Workplane('XY').box(w,l,t)
    if r: p = p.edges('|Z').fillet(r)
    return p.translate((x,y,z))
def roundstock(r,t,x=0,y=0,z=0):
    return cq.Workplane('XY').circle(r).extrude(t).translate((x,y,z-t/2))
def bore(p,xy,d):
    for x,y in xy:
        p=p.cut(roundstock(d/2,260,x,y))
    return p
def tilt(p,deg):
    return p.rotate((0,0,0),(0,0,1),deg)
def tube(od,id,h):
    return cq.Workplane('XY').circle(od/2).circle(id/2).extrude(h)
def part(name,p):
    assert p.val().isValid() and len(p.solids().vals())==1 and p.val().Volume()>0, name
    p.val().exportStep(str(OUT / f'{name}.step'))
    p.val().exportStl(str(OUT / f'{name}.stl'), tolerance=.045, angularTolerance=.11)
    volumes[name]=round(p.val().Volume()/1000,3)
    return p

def setup():
    # Flexible polymer bumper. Rear web is 1.4 mm. Leave 0.125 mm above it for soft isolation.
    shell=plate(W,H,T,15,z=.1).edges('not |Z').fillet(.72)
    pocket=plate(phone_w+.6,phone_h+.6,8.9,13.3,z=.20)
    face=plate(75.2,158.3,5,13.4,z=6)
    shell=shell.cut(pocket).cut(face)
    # Apple drawing uses a rear view for camera dimensions. Mirror to screen coordinates.
    camera=plate(45.7,46.9,16,11.2,15.3,55.98,-7)
    shell=shell.cut(camera)
    # Open side controls from 31.67 / 45.22 / 59.42 and 56.17 from top.
    for s,offset,length in [(-1,45.65,44),(1,56.17,23.8)]:
        windows=plate(length,6.2,9,2.9).rotate((0,0,0),(1,1,1),120)
        shell=shell.cut(windows.translate((s*39,phone_h/2-offset,0)))
    # USB-C, microphone and loudspeaker apertures.
    for x,w,h in [(0,15,7.6),(-15.7,10.1,4.9),(17.3,13.8,4.9)]:
        window=plate(w,h,9,h*.48).rotate((0,0,0),(1,0,0),90).translate((x,-80,0))
        shell=shell.cut(window)
    # Back cutouts save mass outside button and mounting keep-outs.
    for x,y,w,h in [(0,0,40,48),(-23.8,52.7,17.2,37),(0,-52,52,33)]:
        shell=shell.cut(plate(w,h,9,8,x,y,-6))
    # Four isolated M2 pilot clearances, no projecting hardware against glass.
    shell=bore(shell,mounts,2.3)
    for x,y in mounts:
        sink=cq.Solid.makeCone(1.15,2.35,1.2,cq.Vector(x,y,-5.4))
        shell=shell.cut(sink)
    shell=part('bumper',shell)
    phone=plate(phone_w,phone_h,depth,13.7)
    cam=plate(41,42,4.07,10.6,15.1,56.3,-depth/2-2.035)
    for ref in (phone,cam):
        assert ref.intersect(shell).val().Volume()<1e-5, 'interference with nominal phone'
    return shell,phone,cam
def link(name,length,t,width,pin,slot):
    stock=plate(length+width,width,t,width*.499,length/2)
    stock=bore(stock,[(0,0),(length,0)],pin)
    if slot:
        a,b=slot
        stock=stock.cut(plate(a,b,t+2,min(b*.45,2),length/2))
    return part(name,stock)
def carrier():
    p=plate(80,119,2.4,7)
    for x,y in sxsy:
        p=p.union(roundstock(6,2.4,39*x,51*y))
    for x,y,w,l,r in [(0,0,32,55,5),(0,-46,46,15,4),(12,45,36,17,5)]:
        p=p.cut(plate(w,l,8,r,x,y))
    p=bore(p,mounts,2.3)
    p=bore(p,[(39*x,51*y) for x,y in sxsy],3.2)
    p=bore(p,[(34*x,44*y) for x,y in sxsy],2.2)
    return part('walking-frame',p)

def aircraft():
    bridge=plate(79,93,3,6)
    bridge=bore(bridge,mounts,2.3)
    bridge=bore(bridge,pivot,3.2)
    # Index pin along arm axis. Remove to fold. Separate from main pivot.
    bridge=bore(bridge,[(x*29+x*96*7/span,y*35+y*73*7/span) for x,y in sxsy],2.2)
    bridge=bore(bridge,[(15.25*x,15.25*y) for x,y in sxsy],3.2)
    bridge=bridge.cut(plate(20,25,7,5))
    for sign in [-1,1]:
        bridge=bridge.cut(plate(28,8,6,3,y=sign*35))
        bridge=bridge.cut(plate(8,29,6,3,x=sign*29))
    bridge=part('flight-frame',bridge)
    # Flat arm, removable standoff and motor flange. 16 mm PCD, through access to bolts.
    pattern=[(8*cos(radians(d)),8*sin(radians(d))) for d in range(0,360,90)]
    arm=plate(span+14,14,4,6.95,span/2).union(roundstock(14,4,span))
    arm=bore(bore(arm,[(0,0)],3.2),[(7,0)],2.2)
    arm=bore(arm,[(span+x,y) for x,y in pattern],3.3)
    arm=bore(arm,[(span,0)],7)
    arm=arm.cut(plate(91,10.2,7,4.8,58))
    arm=part('rotor-boom',arm)
    flange=part('motor-plate',bore(tube(28,7,3.5),pattern,3.3))
    boss=part('pylon',bore(tube(24,10,15),pattern,3.3))
    return bridge,arm,flange,boss

def assemble(label,objects):
    a=cq.Assembly(name=label)
    boxes={}
    for name,p,hue in objects:
        assert p.val().isValid(), name
        a.add(p,name=name,color=cq.Color(*hue))
        boxes[name]=p.val().BoundingBox()
    overlaps=0
    for (u,p,_),(v,q,_) in combinations(objects,2):
        b,c=boxes[u],boxes[v]
        if any(min(getattr(b,d+'max'),getattr(c,d+'max'))-max(getattr(b,d+'min'),getattr(c,d+'min'))<1e-5 for d in 'xyz'):
            continue
        overlaps+=1
        volume=p.val().intersect(q.val()).Volume()
        assert volume<.0001,(label,u,v,volume)
    path=OUT / f'{label}.step'
    a.export(str(path))
    read=cq.importers.importStep(str(path))
    assert len(read.solids().vals())==len(objects), (label,len(read.solids().vals()),len(objects))
    print(label,len(objects),'solids; checked',overlaps,'possible overlaps; STEP round trip OK',flush=True)

titanium=(.60,.62,.65)
dark=(.12,.14,.16)
safety=(.93,.29,.04)
blue=(.17,.42,.62)
volumes={}
shell,phone,cam=setup()
base=[('Case',shell,titanium),('Phone_envelope',phone,dark),('Camera_envelope',cam,blue)]
walk=carrier()
upper=link('femur',31,7,12,3.2,(18,7.4))
lower=link('tibia',39,7,10,3.2,(23,5))
foot=part('toe-pad',bore(plate(12,8,5,2),[(0,0)],3.2))
spacer=part('walking-spacer',tube(6,2.3,4.15))
gait=base+[('Walker',walk.translate((0,0,-11)),dark)]
for i,(x,y) in enumerate(mounts):
    gait.append((f'Isolator_{i}',spacer.translate((x,y,-9.8)),safety))
# The articulation is a design envelope. Spline holes and motor brackets require physical measurements.
for i,(x,y) in enumerate(sxsy):
    a=degrees(atan2(y*.65,x))
    def place(p,angle,pt,side):
        return tilt(p.rotate((0,0,0),(0,0,1),angle).rotate((0,0,0),(1,0,0),90).translate((pt[0],side,pt[1])),a).translate((39*x,51*y,-22.5))
    knee=(31*cos(radians(24)),31*sin(radians(24)))
    ankle=(knee[0]+39*cos(radians(-77)),knee[1]+39*sin(radians(-77)))
    gait.extend([(f'Upper_{i}',place(upper,24,(0,0),0),titanium),(f'Lower_{i}',place(lower,-77,knee,9),titanium),(f'Pad_{i}',place(foot,0,ankle,15.1),dark)])
assemble('stride-walk',gait)
deck,arm,flange,boss=aircraft()
stand=part('flight-spacer',tube(6,2.3,14.35))
flight=base+[('Bridge',deck.translate((0,0,-21.5)),dark),
('Stack_keepout',plate(48,46,23,2,z=-35.5),blue),
('Battery_keepout',plate(35,73,28.5,2,z=-63),dark)]
for i,((x,y),(u,v)) in enumerate(zip(pivot,motor)):
    a=degrees(atan2(v-y,u-x))
    mx,my=mounts[i]
    flight.extend([(f'Spacer_{i}',stand.translate((mx,my,-20)),safety),
        (f'Boom_{i}',tilt(arm,a).translate((x,y,-25)),dark),
        (f'Pylon_{i}',tilt(boss,a).translate((u,v,-23)),titanium),
        (f'Motor_mount_{i}',tilt(flange,a).translate((u,v,-8)),dark),
        (f'Motor_body_{i}',roundstock(13.75,20.2,u,v,5.6),titanium),
        (f'Prop_sweep_{i}',roundstock(rotor_radius,3,u,v,20),blue)])
assemble('stride-fly',flight)
gaps=[dist(m,n)-2*rotor_radius for m,n in combinations(motor,2)]
corner=min(hypot(abs(x)-W/2,abs(y)-H/2)-rotor_radius for x,y in motor)
assert min(gaps)>0 and corner>0
print('Nominal clearances, mm',min(gaps),round(corner,2),'Volumes cc',volumes,flush=True)

# Pico shares only the bumper and 50 × 48 fixing grid with Stride.
def biped():
    spine=plate(65,143,3,9,y=-8)
    spine=spine.union(plate(119,15,3,6,y=38))
    spine=spine.union(plate(67,35,3,8,y=-91))
    spine=bore(spine,mounts,2.3)
    spine=bore(spine,[(s*x,y) for s in [-1,1] for x,y in [(23,-102),(54,38)]],3.2)
    for x,y,w,l in [(0,0,35,49),(0,-55,33,45),(-17,50,18,19)]:
        spine=spine.cut(plate(w,l,10,6,x,y))
    spine=part('pico-spine',spine)
    # Cheeks mount on opposite faces of each 26 mm drive. Adjacent links use separate planes.
    thigh=link('pico-thigh',45,2.5,18,3.2,(24,9))
    shin=link('pico-shin',45,2.5,15,3.2,(22,8))
    humerus=link('pico-arm',47,4,12,3.2,(23,6))
    ulna=link('pico-forearm',45,4,11,3.2,(22,5))
    pad=plate(42,76,9,9).edges('not |Z').fillet(1.25)
    pad=bore(pad,[(12*x,22*y) for x,y in sxsy],2.3)
    for y in [-23,23]:
        pad=pad.cut(plate(13,15,10,5,0,y))
    pad=pad.cut(plate(21.2,28,4,1,0,-8,-4.5))
    pad=part('pico-foot',pad)
    backer=part('pico-isolator',tube(6,2.3,16.35))
    bot=base+[('Backbone',spine.translate((0,0,-23.5)),titanium)]
    for i,(x,y) in enumerate(mounts):
        bot.append((f'Isolator_{i}',backer.translate((x,y,-22)),safety))
    # Shoulder and hip pivot lines. Stepping actuators represented by pitch envelopes only.
    for s in [-1,1]:
        side='R' if s>0 else 'L'
        for n,z in enumerate([-102,-147,-192]):
            bot.append((f'{side}_Pitch_{n}',plate(20,34,26,2,23*s,z,-8),dark))
        for sign in [-1,1]:
            edge='out' if sign*s>0 else 'in'
            for name,p,x,y in [('Thigh',thigh,11.5,-102),('Shin',shin,14.4,-147)]:
                bar=tilt(p,-90).rotate((0,0,0),(0,1,0),90).translate((23*s+sign*x,y,-8))
                bot.append((f'{side}_{name}_{edge}',bar,titanium))
        bot.extend([(side+'_Foot',pad.rotate((0,0,0),(1,0,0),90).translate((s*23,-212.5,0)),dark),
                    (side+'_UpperArm',tilt(humerus,-90).translate((54*s,38,-8)),titanium),
                    (side+'_Forearm',tilt(ulna,-90+s*7).translate((54*s,-9,-3.6)),safety)])
    assemble('pico-stand',bot)
biped()
