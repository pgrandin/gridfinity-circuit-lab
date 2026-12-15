"""Blender 4.3 preview. Released STL geometry; visible jacks/leads are display proxies."""
import bpy, json, math, sys
from pathlib import Path
from mathutils import Vector
assets,out=(Path(x).resolve() for x in sys.argv[sys.argv.index('--')+1:][:2])
out.mkdir(parents=True,exist_ok=True)
cfg=json.loads(Path(__file__).with_name('modules.json').read_text())
P=cfg['interface']; modules=cfg['modules']
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
def mat(name,color,metal=0,rough=.4,printed=False):
    m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=(*color,1)
    nt=m.node_tree;n=nt.nodes;link=nt.links
    s=n.get('Principled BSDF');s.inputs['Base Color'].default_value=(*color,1)
    s.inputs['Metallic'].default_value=metal;s.inputs['Roughness'].default_value=rough
    if printed:
        t=n.new('ShaderNodeTexCoord')
        w=n.new('ShaderNodeTexWave');w.bands_direction='Z';w.wave_profile='SIN';w.inputs['Scale'].default_value=3.14
        link.new(t.outputs['Object'],w.inputs['Vector'])
        f=n.new('ShaderNodeTexNoise');f.inputs['Scale'].default_value=3.2;f.inputs['Detail'].default_value=2
        link.new(t.outputs['Object'],f.inputs['Vector'])
        bump1=n.new('ShaderNodeBump');bump1.inputs['Strength'].default_value=.11;bump1.inputs['Distance'].default_value=.12
        link.new(f.outputs['Fac'],bump1.inputs['Height'])
        bump2=n.new('ShaderNodeBump');bump2.inputs['Strength'].default_value=.12;bump2.inputs['Distance'].default_value=.16
        link.new(bump1.outputs['Normal'],bump2.inputs['Normal']);link.new(w.outputs['Fac'],bump2.inputs['Height'])
        link.new(bump2.outputs['Normal'],s.inputs['Normal'])
    return m
graphite=mat('Graphite PLA',(.117,.145,.160),rough=.50,printed=True)
pwr=mat('Slate-blue PLA',(.047,.143,.216),rough=.48,printed=True)
legend=mat('Warm-white printed legend',(.86,.90,.86),rough=.53)
black=mat('Black jack insulator',(.018,.023,.026),rough=.29)
silver=mat('Nickel-plated contacts',(.58,.65,.71),.72,.27)
red=mat('Red patch lead',(.62,.027,.025),rough=.33)
yellow=mat('Yellow patch lead',(.81,.45,.025),rough=.35)
blue=mat('Blue patch lead',(.03,.15,.65),rough=.32)
dark=mat('Black patch lead',(.027,.034,.043),rough=.37)
red_led=mat('Unlit red LED',(.58,.018,.019),rough=.22)
green_led=mat('Unlit green LED',(.049,.51,.027),rough=.22)
stage=mat('Warm gray photography surface',(.27,.31,.32),rough=.79)

def put_mesh(path,name,at,mat):
    bpy.ops.wm.stl_import(filepath=str(path))
    ob=bpy.context.object;ob.name=name;ob.location=at;ob.data.materials.append(mat);return ob
def turn(name,x,y,z,profile,material,segments=48):
    verts=[(r*math.cos(i*2*math.pi/segments),r*math.sin(i*2*math.pi/segments),h) for r,h in profile for i in range(segments)]
    nf=len(profile); faces=[]
    for k in range(nf):
        j=(k+1)%nf
        for i in range(segments):
            ii=(i+1)%segments
            faces.append((k*segments+i,k*segments+ii,j*segments+ii,j*segments+i))
    mesh=bpy.data.meshes.new(name);mesh.from_pydata(verts,[],faces);mesh.update()
    o=bpy.data.objects.new(name,mesh);sc.collection.objects.link(o);o.location=(x,y,z);o.data.materials.append(material);return o
def cylinder(name,x,y,z,r,dep,mat,bevel=.15):
    bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=r,depth=dep,location=(x,y,z))
    ob=bpy.context.object;ob.name=name;ob.data.materials.append(mat)
    if bevel:
        b=ob.modifiers.new('Rounded production edges','BEVEL');b.width=bevel;b.segments=3
        n=ob.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
    return ob
def sphere(name,x,y,z,r,color,scale=(1,1,1)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,radius=r,location=(x,y,z))
    ob=bpy.context.object;ob.name=name;ob.scale=scale;ob.data.materials.append(color)
    for q in ob.data.polygons:q.use_smooth=True
    return ob
def curve(name,points,color,radius=.98):
    data=bpy.data.curves.new(name,'CURVE');data.dimensions='3D';data.bevel_depth=radius;data.bevel_resolution=4;data.resolution_u=20
    s=data.splines.new('BEZIER');s.bezier_points.add(len(points)-1)
    for p,v in zip(s.bezier_points,points):
        p.co=v;p.handle_left_type=p.handle_right_type='AUTO'
    # The first and last centimetre leave the strain relief coaxially.
    for i,direction in [(0,1),(-1,-1)]:
        p=s.bezier_points[i];p.handle_left_type=p.handle_right_type='FREE'
        p.handle_left=p.co+Vector((0,0,-3*direction));p.handle_right=p.co+Vector((0,0,3*direction))
    o=bpy.data.objects.new(name,data);sc.collection.objects.link(o);data.materials.append(color)
    return o

cells=[
    ['power_9v','switch','resistor_1k','led_red','button','diode'],
    [None,'junction','resistor_4k7','led_green','button_nc','capacitor'],
    ['capacitor_1uf','resistor_10k','resistor_100k','transistor_npn','pot_10k','selector'],
    ['light_sensor','piezo',None,None,None,None],
]
anchors={m:(c,r) for r,row in enumerate(cells) for c,m in enumerate(row) if m}
assert len(anchors)==19 and set(anchors)=={m['id'] for m in modules}
occupied=set();ports={}; z=P['tile_z']; thickness=P['lid_thickness']; pitch=P['pitch']
for m in modules:
    key=m['id']; col,row=anchors[key]; rows=m.get('rows',1)
    for rr in range(row,row+rows):
        assert (col,rr) not in occupied and rr<4; occupied.add((col,rr))
    x=(col-2.5)*pitch;y=(row-1.5+(rows-1)/2)*pitch
    color=pwr if key=='power_9v' else graphite
    put_mesh(assets/(key+'_shell.stl'),key+' shell',(x,y,0),color)
    lid=put_mesh(assets/(key+'_lid.stl'),key+' lid',(x,y,z-thickness),color)
    panel_top = max(v.co.z for v in lid.data.vertices) - .39  # raised legend
    lid.location.z = z - panel_top
    lid.data.materials.append(legend)
    for f in lid.data.polygons:
        if max(lid.data.vertices[i].co.z for i in f.vertices)>panel_top+.045:f.material_index=1
    fy=y-(rows-1)*pitch/2+P['jack_y_from_front_cell_center']
    cxys=[(x-11,fy),(x+11,fy)]+([(x,fy+21)] if len(m['ports'])==3 else [])
    for pname,(cx,cy) in zip(m['ports'],cxys):
        # D8.6 from listing; top stack/recess and contacts are illustrative.
        turn(key+' '+pname+' black jack',cx,cy,z,[(1.85,0),(4.3,0),(4.3,2.75),(4.05,3),(2.05,3),(1.85,2.8)],black)
        turn('Recessed 2 mm contact',cx,cy,z,[(1,.35),(1.85,.35),(1.85,1.4),(1.15,1.4),(1,1.25)],silver)
        cylinder('Jack shadow floor',cx,cy,z+.3,1.03,.12,black,0)
        ports[key,pname]=(cx,cy)
    for xx in (-16,16):
        for yy in (-(pitch*rows-.5)/2+3.75,(pitch*rows-.5)/2-3.75):
            cylinder('Countersunk screw head',x+xx,y+yy,z+.02,2.2,.15,silver,.05)
    k=m['kind'];cy=y+m.get('control_y',16 if rows==2 else 7)
    if k in ('toggle','power','selector'):
        cylinder('Panel switch hex nut',x,cy,z+.8,4.7,1.5,silver,.1)
        ob=cylinder('Toggle lever',x,cy-.8,z+5.3,1.45,9.0,silver,.45);ob.rotation_euler.x=-.24
    elif k=='button':
        cylinder('Button trim',x,cy,z+.7,7.4,1.45,silver)
        cylinder('Button cap',x,cy,z+2.65,5.05,3.4,red if key=='button' else black,.65)
    elif k=='pot':
        cylinder('Potentiometer knob',x,cy,z+4.85,7.5,9.4,black,.86)
        cylinder('Knob index mark',x+3,y+m['control_y'],z+9.64,.53,.14,legend,0)
    elif k in ('led','photo'):
        r=1.65 if k=='photo' else 2.6
        led=sphere('Unlit '+k,x,cy,z+r*.73,r,black if k=='photo' else (green_led if key=='led_green' else red_led),(1,1,1.18))
assert len(ports)==42 and len(occupied)==22

def jumper(a,b,color,bulge=0,long=False):
    x,y=ports[a];xx,yy=ports[b]
    for tx,ty in ((x,y),(xx,yy)):
        cylinder('Straight insulated plug grip',tx,ty,z+8.4,3.2,10.8,color,.55)
        for j in range(3):
            cylinder('Plug strain-relief rib',tx,ty,z+13.4+1.04*j,2.10-.15*j,.72,color,.22)
    a3=(x,y,z+15.7);b3=(xx,yy,z+15.7)
    if long:
        pts=[a3,(x-3,y-9,64),(x-7,y-24,57),(x+21,y-36,46),(xx-26,yy-38,45),(xx+2,yy-17,57),(xx+2,yy-7,65),b3]
    else:
        pts=[a3,(x+(xx-x)*.28,y+(yy-y)*.22+bulge,66),(x+(xx-x)*.73,y+(yy-y)*.78+bulge,66),b3]
    curve('Patch cable',pts,color)
# A closed wiring path; the battery switch is on the power module. Nothing is glowing.
jumper(('power_9v','+'),('switch','A'),red,8)
jumper(('switch','B'),('resistor_1k','A'),yellow,-3)
jumper(('resistor_1k','B'),('led_red','+'),blue,-3)
jumper(('power_9v','-'),('led_red','-'),dark,long=True)
bpy.ops.mesh.primitive_plane_add(size=1400,location=(0,0,-.12))
bpy.context.object.data.materials.append(stage)
def aim(o,p):
    o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
def area(name,at,power,size):
    bpy.ops.object.light_add(type='AREA',location=at);o=bpy.context.object;o.name=name;o.data.energy=power;o.data.shape='DISK';o.data.size=size;aim(o,(0,0,22))
area('Large front softbox',(-190,-160,310),1750000,270)
area('Broad fill',(175,-36,235),920000,220)
area('Rear edge light',(-8,215,230),1150000,210)
sc.world=bpy.data.worlds.new('Soft gray studio');sc.world.use_nodes=True
sc.world.node_tree.nodes.get('Background').inputs[0].default_value=(.24,.27,.30,1)
sc.world.node_tree.nodes.get('Background').inputs[1].default_value=.4
bpy.ops.object.camera_add(location=(84,-225,458));cam=bpy.context.object;sc.camera=cam
cam.data.type='ORTHO';cam.data.ortho_scale=335;cam.data.clip_end=2000
aim(cam,(0,0,22))
sc.render.engine='CYCLES';sc.cycles.samples=56;sc.cycles.use_denoising=False
sc.render.resolution_x=1850;sc.render.resolution_y=1450;sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG';sc.render.filepath=str(out/'Gridfinity_Circuit_Lab_All_19.png')
sc.view_settings.view_transform='AgX'
if '--draft' in sys.argv:
    sc.render.resolution_percentage=52;sc.cycles.samples=8
    sc.render.filepath=str(out/'draft.png')
bpy.ops.render.render(write_still=True)
