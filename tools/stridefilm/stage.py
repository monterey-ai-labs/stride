"""Scale in metres. Natural wood on the indoor workbench, stone at the water's edge."""
def texture(name,width,depth,width_m,roughness):
 m=make(name,(.5,)*3,roughness)
 bs=m.node_tree.nodes['Principled BSDF']
 uv=node(m,'TexCoord')
 mult=node(m,'VectorMath');mult.operation='MULTIPLY'
 mult.inputs[1].default_value=(width/width_m,depth/width_m,1)
 connect(m,uv,'Generated',mult,0)
 def image(kind):
  tex=node(m,'TexImage');tex.image=b.data.images.load(str(base/(name+'_'+kind+'.jpg')))
  if kind!='Diffuse':tex.image.colorspace_settings.name='Non-Color'
  connect(m,mult,0,tex,'Vector')
  return tex
 diff=image('Diffuse');connect(m,diff,0,bs,'Base Color')
 nm=node(m,'NormalMap');nm.inputs['Strength'].default_value=.77
 connect(m,image('nor_gl'),0,nm,'Color');connect(m,nm,0,bs,'Normal')
 n=node(m,'Math');n.operation='MULTIPLY_ADD'
 n.inputs[1].default_value=.53;n.inputs[2].default_value=.44*roughness
 connect(m,image('Rough'),0,n,0);connect(m,n,0,bs,'Roughness')
 return m
def prop(n,pos,scale=1,rz=0):
 b.ops.import_scene.gltf(filepath=str(base/(n+'.gltf')))
 group=empty(n)
 for o in b.context.selected_objects:
  if o.parent is None:o.parent=group
 group.scale=(scale,)*3;group.rotation_euler.z=rz;group.location=pos
 return group
def environment(angle):
 vec=node(world,'TexCoord');mapper=node(world,'Mapping')
 mapper.inputs['Rotation'].default_value=(0,0,angle*pi/180)
 connect(world,vec,'Generated',mapper,'Vector');connect(world,mapper,0,t,'Vector')
if mode=='p':
 environment(62)
 bg.inputs[1].default_value=.21
 desk=texture('white_maple_veneer',1.4,.96,1.52,.28)
 cube((0,-.01,-.022),(1.4,.96,.044),desk,None,.009)
 prop('rubber_duck_toy',(.232,.204,0),.27,-.76)
 prop('potted_plant_02',(-.347,.262,.0001),.42,.47)
 # Turned dowels and hand-painted wooden blocks establish the scale of the desk.
 blockts=[make('Raspberry',(.66,.04,.037)),make('Blue',(.032,.20,.53)),make('Beech',(.74,.5,.26)),make('Gold',(.97,.45,.019)),make('Teal',(.038,.48,.43))]
 for j,(x1,y1,z1,rz,mat,side) in enumerate([(-.191,.104,.023,.34,2,.046),(-.191,.104,.068,.18,1,.044),(-.191,.104,.11,.66,0,.04),(-.133,.142,.022,-.21,3,.044),(.173,.233,.021,-.11,4,.042),(.31,.25,.024,.44,2,.048)]):
  cube((x1,y1,z1),(side,)*3,blockts[mat],None,.0025).rotation_euler.z=rz
 for mat in blockts:rough(mat,1480,.14,.00006)
 light((-.44,.06,.71),(0,.1,0),9.8,(1.,.78,.61),.62,.71)
 light((.18,.54,.56),(0,0,.13),6.5,(1.,.88,.71),.4,.45)
 light((.46,-.55,.56),(0,0,.13),3.3,(.64,.80,1.),.45,.52)
 light((-.12,-.62,.16),(0,0,.16),.42,(1.,1.,1.),.052,.24)
elif mode!='c':
 environment(19)
 bg.inputs[1].default_value=.165
 bench=texture('natural_walnut_veneer',1.78,1.10,.86,.40)
 cube((0,-.19,-.017),(1.78,1.10,.034),bench,None,.002)
 prop('binder_notebook',(-.255,.113,.0005),.85,-.36)
 b.data.objects['binder_notebook_closed'].hide_render=True
 prop('potted_plant_02',(-.395,.211,.0001),.47)
 graphite=make('Graphite',(.009,.012,.016),.32,.07)
 porcelain=make('Fired ceramic',(.77,.739,.624),.21)
 copper=make('Pen',(.25,.163,.074),.25,.88)
 pen=empty('Pen')
 for z,l,r1,m in [(0,.136,.004,graphite),(-.029,.004,.00425,copper),(-.069,.003,.0034,copper),(.069,.002,.0039,copper)]:
  cyl((0,0,z),r1,l,m,pen,32,.0003)
 pen.location=(-.15,.13,.0043);pen.rotation_euler=(pi/2,0,-.35)
 # Glazed stoneware, a fine porcelain lip and visible coffee at the top.
 mug=empty('Cup')
 cyl((0,0,.049),.039,.098,porcelain,mug,72,.0042)
 cyl((0,0,.097),.035,.0023,make('Coffee',(.035,.013,.006),.17),mug,72)
 for rad,height in [(.037,.0978),(.032,.002)]:
  b.ops.mesh.primitive_torus_add(major_radius=rad,minor_radius=.0021,location=(0,0,height))
  apply(b.context.object,porcelain,mug)
 b.ops.mesh.primitive_torus_add(major_radius=.026,minor_radius=.005,location=(.04,0,.05))
 handle=b.context.object;handle.rotation_euler.x=pi/2;handle.scale.y=1.1;apply(handle,porcelain,mug)
 mug.location=(.245,.175,0);mug.rotation_euler.z=-.27
 # Stack of papers, back of a workstation.
 pale=make('Paper',(.70,.68,.62),.84);dark=make('Linen',(.073,.097,.129),.82)
 for i in range(3):
  z=.018*i
  for h,width,mat in [(.001,.002,dark),(.009,.014,pale),(.017,.002,dark)]:
   part=cube((.434,.083,z+h),(.16,.20,width),mat,None,.0007)
   part.rotation_euler.z=.3+.085*i
 light((.58,.14,.56),(0,-.06,0),9.7,(1.,.85,.70),.41,.66)
 light((-.48,.45,.43),(0,-.04,.024),3.1,(.71,.88,1.),.26,.75)
 light((-.26,-.38,.28),(0,-.06,0),2.3,(.81,.91,1.),.48,.2)
 # Thin strip caught by the polished edges of the phone.
 light((-.65,-.12,.18),(-.01,0,.045),.86,(1.,.65,.42),.053,.32)
else:
 environment(-163.5)
 bg.inputs[1].default_value=.75
 stone=texture('rough_concrete',1.1,.66,.69,.7)
 cube((.03,-.10,-.12),(1.1,.66,.24),stone,None,.007)
 light((.39,-.42,.55),(0,0,.03),4.6,(.70,.82,1.),.5,.66)
