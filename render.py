"""Illustrative assembled CAD view. Hardware is a display proxy."""
import bpy, json, sys, math
from pathlib import Path
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:]
src=Path(a[0]); output=Path(a[1]).resolve()
cfg=json.loads(Path(__file__).with_name('modules.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
def mat(name,color,metal=0,rough=.44):
    m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
    s=m.node_tree.nodes.get('Principled BSDF')
    s.inputs['Base Color'].default_value=(*color,1); s.inputs['Metallic'].default_value=metal;s.inputs['Roughness'].default_value=rough
    return m
body=mat('Gray printed shell',(.145,.174,.20)); light=mat('Ivory raised legend',(.86,.87,.81)); pwr=mat('Power tile slate',(.10,.23,.34))
trim=mat('Dark insulator',(.020,.024,.030)); red=mat('Positive red',(.48,.018,.018)); blue=mat('Blue junction',(.025,.135,.37)); steel=mat('Nickel plated',(.35,.40,.45),.77)
led=mat('Red LED epoxy',(.72,.018,.024),0,.19)
ground=mat('Background',(.055,.072,.09),0,.65)
def add_stl(p,name,xyz,col):
    bpy.ops.wm.stl_import(filepath=str(p.resolve())); ob=bpy.context.object; ob.name=name; ob.location=xyz; ob.data.materials.append(col); return ob
def cyl(name,x,y,z,r,d,col):
    bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=r,depth=d,location=(x,y,z)); o=bpy.context.object;o.name=name;o.data.materials.append(col);return o
def ring(name,x,y,z,outer,inner,dep,c):
    count=48
    v=[(x+r*math.cos(2*math.pi*i/count),y+r*math.sin(2*math.pi*i/count),zz) for zz in (z,z+dep) for r in (outer,inner) for i in range(count)]
    f=[]
    for i in range(count):
        j=(i+1)%count;n=count
        f.extend([(i,j,2*n+j,2*n+i),(n+j,n+i,3*n+i,3*n+j),(2*n+i,2*n+j,3*n+j,3*n+i),(j,i,n+i,n+j)])
    m=bpy.data.meshes.new(name);m.from_pydata(v,[],f);m.update();ob=bpy.data.objects.new(name,m);sc.collection.objects.link(ob);ob.data.materials.append(c)
present=[m for m in cfg['modules'] if (src/(m['id']+'_shell.stl')).is_file()]
expansion=len(present)==10 and all(m.get('wave',1)==2 for m in present)
R1={m['id']:pos for m,pos in zip(cfg['modules'][:9],[(-85,23),(-36,47),(13,47),(62,47),(-36,-2),(13,-2),(62,-2),(-36,-51),(13,-51)])}
R2={key:pos for key,pos in zip(('pot_10k','selector','led_green','resistor_10k','resistor_100k','capacitor_1uf','button_nc','transistor_npn','light_sensor','piezo'),[(-109,27),(-59,27),(-9,49),(41,49),(91,49),(-9,-1),(41,-1),(91,-1),(-9,-51),(41,-51)])}
green=mat('Green LED epoxy',(.06,.58,.04),0,.2)
photo=mat('Clear photo sensor proxy',(.34,.30,.17),0,.21)
def position(m,i):
    if expansion: return R2[m['id']]
    if len(present)==9 and m['id'] in R1: return R1[m['id']]
    if len(present)==1: return (0,0)
    return ((i%5-2)*55,(1.5-i//5)*95)
for i,m in enumerate(present):
    x,y=position(m,i)
    key=m['id'];color=pwr if key=='power_9v' else body
    add_stl(src/(key+'_shell.stl'),key+' shell',(x,y,0),color)
    t=add_stl(src/(key+'_lid.stl'),key+' lid',(x,y,38.8),color)
    panel_top=max(v.co.z for v in t.data.vertices)-.39
    t.location.z=42-panel_top
    t.data.materials.append(light)
    for p in t.data.polygons:
        if max(t.data.vertices[i].co.z for i in p.vertices)>panel_top+.05: p.material_index=1
    power=key=='power_9v'; long=m.get('rows',1)==2; py=y-10-(21 if long else 0)
    for n,(cx,cy) in enumerate([(x-11,py),(x+11,py)]+([(x,py+21)] if len(m['ports'])==3 else [])):
        c=red if (power or m['kind'] in ('led','piezo')) and n==0 else blue if len(m['ports'])==3 else trim
        ring('Insulated jack',cx,cy,42,4.3,1.85,3,trim)
        ring('Recessed metal center',cx,cy,42.1,1.84,1,1.3,steel)
        cyl('Socket depth proxy',cx,cy,42.1,1,.2,trim)
    for xx in (-16,16):
        for yy in (-17-(21 if long else 0),17+(21 if long else 0)):
            cyl('Countersunk screw',x+xx,y+yy,42.04,2.1,.13,steel)
    if m['kind'] in ('toggle','power','selector'):
        cy=y+m.get('control_y',16 if long else 7)
        cyl('Toggle nut',x,cy,43,4.7,2,steel)
        o=cyl('Toggle lever',x,cy,47,1.4,8,steel);o.rotation_euler.x=.27
    elif m['kind']=='button':
        cyl('Button collar',x,y+7,43,7.5,2,steel);cyl('Button cap',x,y+7,45,5,3,red)
    elif m['kind']=='pot':
        knob=cyl('Potentiometer knob',x,y+m['control_y'],47,7.5,10,trim)
        cyl('Shaft mark',x+3,y+m['control_y'],52.05,.55,.2,light)
    elif m['kind'] in ('led','photo'):
        r=1.5 if m['kind']=='photo' else 2.5
        bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,radius=r,location=(x,y+7,42.4+r*.36))
        ob=bpy.context.object;ob.scale.z=1.28
        ob.data.materials.append(photo if m['kind']=='photo' else green if key=='led_green' else led)

bpy.ops.mesh.primitive_plane_add(size=1600,location=(0,0,-.10));bpy.context.object.data.materials.append(ground)
def aim(obj,target):
    obj.rotation_euler=(Vector(target)-obj.location).to_track_quat('-Z','Y').to_euler()
def area(loc,power,size):
    bpy.ops.object.light_add(type='AREA',location=loc);o=bpy.context.object;o.data.energy=power;o.data.shape='DISK';o.data.size=size;aim(o,(-10,0,17))
# Blender units here are mm, so area power is scaled for the scene units.
area((-70,-120,240),1450000,165);area((145,35,165),800000,140);area((-110,130,105),550000,125)
bpy.ops.object.camera_add(location=(140,-240,390));cam=bpy.context.object;aim(cam,(-13,3,20));cam.data.type='ORTHO';cam.data.ortho_scale=286 if expansion else 246 if len(present)<=9 else 405;cam.data.clip_end=1800;sc.camera=cam
sc.world=bpy.data.worlds.new("Studio world");sc.world.color=(.20,.20,.20)
sc.render.engine='CYCLES';sc.cycles.samples=25;sc.cycles.use_denoising=False
sc.render.resolution_x=1400;sc.render.resolution_y=1120;sc.render.resolution_percentage=100
sc.view_settings.view_transform='AgX';sc.render.image_settings.file_format='PNG';sc.render.filepath=str(output)
bpy.ops.render.render(write_still=True)
