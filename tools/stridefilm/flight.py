"""The flight module is attached with the arms already locked out prior to spool-up."""
if 'Walker' in obj:
 for part in obj['Walker'].children_recursive:part.hide_render=True
height=64
b.context.view_layer.update()
def lowest(group):
 return min((ob.matrix_world@V(pt)).z for ob in group.children_recursive if ob.type=='MESH' and not ob.hide_render for pt in ob.bound_box)
height=-1000*lowest(obj['DroneGroup'])
print('Flight pack ground',height,flush=True)
# Annular integration of blade coverage for a camera shutter spanning several turns.
def ringmat(label,color,alpha,metal=.44,emit=0.):
 m=make(label,color,.34,metal,emit)
 bs=m.node_tree.nodes['Principled BSDF']
 bs.inputs['Alpha'].default_value=alpha
 return m
rings=[(12,20,ringmat('Root',(.07,.079,.084),.335)),
       (20,29,ringmat('Hub swirl',(.113,.12,.13),.302)),
       (29,45,ringmat('Mid span',(.135,.145,.172),.199)),
       (45,57,ringmat('Tip',(.09,.097,.124),.145)),
       (57,59,ringmat('Silver band',(.47,.52,.58),.116)),
       (59,62,ringmat('Alert band',(.98,.18,.023),.152,.27,.46)),
       (62,63.5,ringmat('Edge',(.086,.095,.118),.132))]
def wash(n):
 rotor=obj[n+'_rotor']
 verts=[];faces=[]
 count=144
 for lo,hi,m in rings:
  offset=len(verts)
  for i in range(count):
   a=2*pi*i/count
   verts.extend([(rr*cos(a),rr*sin(a),0.)for rr in (lo,hi)])
  for i in range(count):
   h=offset+2*i;l=offset+2*((i+1)%count)
   faces.append((h,h+1,l+1,l))
 mesh=b.data.meshes.new(n+' wash');mesh.from_pydata(verts,[],faces);mesh.update()
 blur=b.data.objects.new(n+' spin',mesh);S.collection.objects.link(blur);blur.parent=rotor
 for lo,hi,m in rings:mesh.materials.append(m)
 for i,poly in enumerate(mesh.polygons):poly.material_index=i//count
 return blur
disks={n:wash(n)for n,i,j in names}
blades={n:[o for part in obj[n+'_rotor'].children if 'blade'in part.name.lower()for o in [part,*part.children_recursive]]for n,i,j in names}
blade_mat={}
for ids in blades.values():
 for part in ids:
  if part.type!='MESH': continue
  for slot in part.material_slots:
   if slot.material.name not in blade_mat:blade_mat[slot.material.name]=slot.material.copy()
   slot.material=blade_mat[slot.material.name]
print('Blades',len(blades['LF']),flush=True)
def flight(f):
 t=(f-169)/24
 # Weight comes off the pad before the pilot tilts forward.
 k=ease(f,204,245);run=ease(f,241,298)
 roll=.018*sin(f*.34)*k-.055*run
 pitch=.022*sin(f*.215)*k-.112*sin(run*pi)
 yaw=-.095-.21*k-.29*run+.014*sin(f*.158)*k
 pos=gl(-19*k+69*run+10*cos(t*5)*k,height+215*k+22*sin(t*4.7)*k+186*run,-34*k-402*run)
 root.location=pos
 setq(root,qy(yaw)@qx(pitch)@qz(roll))
 for n,i,j in names:
  leg(n,j*pi/2,0,-pi)
  phase=max(0,f-181.)*.19
  # Alternating motor directions cancel yaw.
  setq(obj[n+'_rotor'],qy(i*j*(.263+phase*phase*1.26)))
  blurred=f>=197
  if n=='LF':
   for mat in blade_mat.values():
    mat.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value=max(.01,1.-ease(f,187,197))
   for lo,hi,mat in rings:
    if 'opacity' not in mat:mat['opacity']=mat.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value
    mat.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value=mat['opacity']*ease(f,187,196)
  for o in blades[n]:o.hide_render=blurred
  disks[n].hide_render=f<188
 return pos
def flightshot(f,pos):
 k=ease(f,157,259);later=ease(f,228,304)
 bearing=.62+.34*k+.08*later
 lead=.71+.055*k+.115*later
 above=.545-.480*k+.216*later
 eye=V((lead*sin(bearing)+pos.x*.62,-lead*cos(bearing)+pos.y*.91,pos.z+above))
 target=pos+V((.003,.007,.027*sin(k*pi)))
 camera(eye,target,46.5+2.8*k,(eye-target).length-.032,7.6)
