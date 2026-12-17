"""Generate the Gridfinity beginner lab. Units: mm; +Y is the rear."""
from pathlib import Path
import argparse, json, math
import cadquery as cq
ROOT=Path(__file__).resolve().parent
CFG=json.loads((ROOT/'modules.json').read_text())
P=CFG['interface']
M=CFG['modules']

def box(w,h,d,x=0,y=0,z=0):
    return cq.Workplane('XY').box(w,h,d,centered=(True,True,False)).val().translate((x,y,z))
def rr(w,h,r,d,x=0,y=0,z=0):
    return cq.Workplane('XY').box(w,h,d,centered=(True,True,False)).edges('|Z').fillet(r).val().translate((x,y,z))
def cylinder(d,h,x,y,z):
    return cq.Solid.makeCylinder(d/2,h,cq.Vector(x,y,z))
def foot_wire(w,r,cy,z):
    shape=rr(w,w,r,0.2,0,cy,z)
    return min(shape.Faces(),key=lambda f:f.Center().z).outerWire()
def foot(cy):
    return cq.Solid.makeLoft([foot_wire(w,r,cy,z) for z,w,r in P['foot_profile']],True)
def layout(m):
    n=m.get('rows',1); pitch=P['pitch']
    return n,pitch*n-P['xy_gap'],-(n-1)*pitch/2
def screw_positions(m):
    _,h,_=layout(m); return [(x,y) for x in (-16,16) for y in (-h/2+3.75,h/2-3.75)]
def jack_positions(m):
    _,_,front=layout(m); x=P['jack_pitch']/2; y=front+P['jack_y_from_front_cell_center']
    return [(-x,y),(x,y)]+([(0,y+21)] if len(m['ports'])==3 else [])

# Each exposed cell edge gets the same vertical T slot. Local X points
# out of the box. The origin is the pitch line, halfway across the seam.
SLOT_DEPTH = 3.15
LIP = 1.40
MOUTH = 6.8
HEAD = 10.8
BACK = 1.25
SIDE = 1.4
KEY_FITS = {'snug': .15, 'standard': .20, 'loose': .25}


def joint_sites(m):
    n, _, front = layout(m)
    pitch = P['pitch']
    for i in range(n):
        y = front + i*pitch
        yield pitch/2, y, 0
        yield -pitch/2, y, 180
    yield 0, n*pitch/2, 90
    yield 0, -n*pitch/2, -90


def at_site(part, site):
    x, y, angle = site
    return part.rotate((0,0,0), (0,0,1), angle).translate((x,y,0))


# All slot dimensions use assembled coordinates. X is normal to the seam,
# Y runs along the seam and Z starts at the underside of a Gridfinity foot.
KEY_BOTTOM = 5.4       # clear of the divider even on a 5 mm grid
KEY_TOP = 38.6
STOP = 10.4
HOOK = 4.15
HOOK_END = 11.4
ARM_INSIDE = 1.60
ARM_OUTSIDE = 3.10
ROOT_Z = 32.0
RELEASE = 1.42         # inward travel per tab at its end


def joint_wall():
    # The rib stays above the floor. Only the recessed track continues
    # through the foot. The track opens downwards, clear of the wiring.
    z, top = P['floor_z'], P['tile_z'] - P['lid_thickness']
    gap = P['xy_gap']/2
    depth = SLOT_DEPTH + BACK
    rib = box(depth, HEAD+2*SIDE, top-z, -gap-depth/2, 0, z)
    pocket = box(SLOT_DEPTH-LIP, HEAD, top+2, -gap-(SLOT_DEPTH+LIP)/2, 0, -1)
    def throat(width, low, high):
        return box(LIP+1, width, high-low, -gap-(LIP-1)/2, 0, low)
    # Access for narrow pliers, then a solid retaining ledge and the
    # relief where the two barbs spring out behind both walls.
    mouth = throat(MOUTH, -1, top+1)
    access = throat(HEAD, -1, 8.0)
    catch = throat(9.2, STOP, 14.0)
    return rib, pocket.fuse(mouth, access, catch).clean()


def joint_key(fit='standard'):
    """Closed nose on the print bed, split tabs pointing up."""
    c = KEY_FITS[fit]
    gap = P['xy_gap']/2
    outer, inner = gap+SLOT_DEPTH-c, gap+LIP+c
    end, waist = HEAD/2-c, MOUTH/2-c
    # Build in the installed position first. Wings above and below the
    # flexible section keep both boxes engaged even under a tipping load.
    def profile(points, xmin=-outer, xmax=outer):
        return (cq.Workplane('YZ', origin=(xmin,0,0)).polyline(points)
                .close().extrude(xmax-xmin).val())
    front = profile([(0,KEY_TOP), (waist,KEY_TOP), (waist,ROOT_Z+2),
                   (ARM_OUTSIDE,ROOT_Z), (ARM_OUTSIDE,HOOK_END+1.2),
                   (HOOK,HOOK_END), (HOOK,STOP+.3), (ARM_OUTSIDE,STOP+.3),
                   (ARM_OUTSIDE,7.1), (3.85,6.2), (3.85,KEY_BOTTOM),
                   (0,KEY_BOTTOM)])
    for x0,x1 in ((-outer,-inner),(inner,outer)):
        nose = profile([(2,KEY_TOP),(end,KEY_TOP),(end,ROOT_Z+2),
                        (ARM_OUTSIDE,ROOT_Z),(2,ROOT_Z)],x0,x1)
        toe = profile([(2,8.4),(end,8.4),(end,13.0),
                       (ARM_OUTSIDE,15.4),(2,15.4)],x0,x1)
        front = front.fuse(nose,toe)
    blank = front.fuse(front.mirror('XZ')).clean()
    # Round the end of the split to avoid a sharp notch at the flexure.
    split = box(10,2*ARM_INSIDE,ROOT_Z,0,0,0)
    radius = cq.Solid.makeCylinder(ARM_INSIDE,10,(-5,0,ROOT_Z),(1,0,0))
    clip = blank.cut(split.fuse(radius)).clean()
    clip = clip.rotate((0,0,0),(1,0,0),180).translate((0,0,KEY_TOP))
    return cq.Workplane(obj=clip).faces('<Z').edges().chamfer(.35).val()


def installed_key(printed):
    return printed.rotate((0,0,0),(1,0,0),180).translate((0,0,KEY_TOP))


def joint_sample():
    # The full-length latch needs the real insertion depth and a fixed
    # ceiling in place of the lid. Two touching pads set the 0.5 mm seam.
    _, slot = joint_wall()
    top = P['tile_z']-P['lid_thickness']
    depth = SLOT_DEPTH + BACK
    pad_width = depth + P['xy_gap']/2
    stock = box(depth,20,top,-(P['xy_gap']+depth)/2,0,0)
    pad = box(pad_width,20,2,-pad_width/2,0,0)
    roof = box(12,20,1.6,-6-P['xy_gap']/2,0,top)
    return stock.fuse(pad).cut(slot).fuse(roof).clean()


def export_joints(d):
    parts = {}
    for fit in KEY_FITS:
        key = joint_key(fit)
        parts[fit] = key
        assert key.isValid() and len(key.Solids()) == 1
        for ext in ('stl','step'):
            cq.exporters.export(key, str(d/f'key_{fit}.{ext}'), angularTolerance=.12)
    sample = joint_sample()
    # Stand samples on their roofs. The entrances then face up.
    sample = sample.rotate((0,0,0),(1,0,0),180).translate((0,0,P['tile_z']-P['lid_thickness']+1.6))
    pieces = [sample.translate((-5,0,0)),
              sample.rotate((0,0,0),(0,0,1),180).translate((5,0,0)),
              parts['standard'].translate((0,-23,0))]
    plate = cq.Compound.makeCompound(pieces)
    assert plate.isValid() and len(plate.Solids()) == 3
    cq.exporters.export(plate, str(d/'joint_fit_plate.stl'), angularTolerance=.12)


def shell(m):
    n,h,_=layout(m); w=P['pitch']-P['xy_gap']; base=P['foot_profile'][-1][0]
    floor=P['floor_z']; wall=P['shell_wall']; top=P['tile_z']-P['lid_thickness']
    s=rr(w,h,4,top-base,z=base).cut(rr(w-2*wall,h-2*wall,2,top-floor+1,z=floor))
    for i in range(n):
        s=s.fuse(foot((i-(n-1)/2)*P['pitch']))
    for x,y in screw_positions(m):
        s=s.fuse(cylinder(6.6,top-floor,x,y,floor))
    for x,y in screw_positions(m):
        s=s.cut(cylinder(P['lid_screw_pilot_d'],8.5,x,y,top-8.4))
    rib, slot = joint_wall()
    sites = list(joint_sites(m))
    s = s.fuse(*(at_site(rib, site) for site in sites))
    s = s.cut(*(at_site(slot, site) for site in sites))
    if m['kind']=='power':
        # 27.7 mm internal width. Retention is an adhesive-backed strap
        # across the body or a fitted nonconductive foam pad, not the snap wires.
        for x in (-15.15,15.15):
            s=s.fuse(box(2.6,42,5,x,3,floor))
        s=s.fuse(box(29,2,4,0,-22.2,floor))
    return s.clean()

# Keep the existing colour boundary at the top of the panel. The shallow
# overlap is buried in the lid, leaving 0.39 mm (two 0.20 mm layers) visible.
EMBED = .08
RELIEF = .39 + EMBED


def raised(t,size,x,y,z):
    return cq.Workplane('XY').text(t,size,RELIEF,font='DejaVu Sans',fontPath=str(ROOT/'fonts'/'DejaVuSans-Bold.ttf'),kind='bold',combine=False).val().translate((x,y,z-EMBED))

# Font sizes and centres in mm. Keep the text between the countersinks on
# short tiles and clear of the controls on the three double-length tiles.
TITLE_LAYOUT = {
    'power_9v': (5.2, 32.0),
    'switch': (5.1, 15.8),
    'button': (4.6, 17.3),
    'button_nc': (4.0, -3.0),
    'led_red': (4.8, 15.6),
    'led_green': (3.5, 15.6),
    'diode': (6.0, 15.6),
    'capacitor': (5.9, 15.6),
    'capacitor_1uf': (4.4, 15.6),
    'junction': (3.8, 17.7),
    'pot_10k': (5.3, 32),
    'selector': (5.6, 32),
    'transistor_npn': (3.0, -17.4),
    'piezo': (3.25, 15.8),
}


def legend(text, size, x, y, z):
    # Centre the raised outlines, including descenders.
    if text in ('+', '-'):
        bar = box(4.4, 1, RELIEF, x, y, z-EMBED)
        return bar if text == '-' else bar.fuse(box(1, 4.4, RELIEF, x, y, z-EMBED))
    letters = raised(text, size, 0, 0, z)
    # Allow an extra nozzle width between glyphs, especially the k and Ω.
    # The current labels have one connected outline per non-space character.
    glyphs = sorted(letters.Solids(), key=lambda g: g.BoundingBox().xmin)
    letters = cq.Compound.makeCompound([g.translate((i*.4, 0, 0))
                                       for i, g in enumerate(glyphs)])
    centre = letters.BoundingBox().center
    return letters.translate((x-centre.x, y-centre.y, 0))


def markings(m):
    key, kind, z = m['id'], m['kind'], P['tile_z']
    if kind == 'photo':
        for word, y in zip(m['label'].split(), (17.3, 12.6), strict=True):
            yield legend(word, 4.6, 0, y, z)
    else:
        if kind == 'resistor':
            size, y = (6.4 if key == 'resistor_100k' else 6.8), 15.6
        else:
            size, y = TITLE_LAYOUT[key]
        yield legend(m['label'], size, 0, y, z)

    for port, (x, y) in zip(m['ports'], jack_positions(m)):
        # On the NC button the long title occupies the strip above the jacks.
        if key == 'button_nc':
            yield legend(port, 4.4, x*.95, y-7.5, z)
        elif x == 0:
            yield legend(port, 5.2, x, y-8.4, z)
        else:
            yield legend(port, 5.2, x, y+(7.4 if kind == 'npn' else 8.8), z)
    if kind == 'power':
        yield legend('OFF / ON', 4.3, 0, 24.7, z)
    if kind in ('pot', 'selector'):
        for letter, x in [('L', -9), ('R', 9)]:
            yield legend(letter, 4.6, x, 25, z)

    # Wider schematic strokes survive a 0.4 mm nozzle and two colour layers.
    if kind == 'resistor':
        yield box(16, 8, RELIEF, 0, 7, z-EMBED).cut(box(14, 6, 1, 0, 7, z-.2))
        for x in (-10.5, 10.5):
            yield box(6, 1, RELIEF, x, 7, z-EMBED)
    elif kind == 'diode':
        yield box(27, 1, RELIEF, 0, 7, z-EMBED).cut(box(8, 2, 1, 0, 7, z-.2))
        yield box(1, 8, RELIEF, 4, 7, z-EMBED)
        yield (cq.Workplane('XY').polyline([(-4.5, 3), (-4.5, 11), (4.5, 7)])
               .close().extrude(RELIEF).val().translate((0, 0, z-EMBED)))
    elif kind == 'capacitor':
        for sign in (-1, 1):
            yield box(11, 1, RELIEF, sign*8, 7, z-EMBED)
            yield box(1, 8, RELIEF, sign*2.5, 7, z-EMBED)
    elif kind == 'npn':
        for x1, y1, x2, y2 in [
            (6, 7, 10, 7), (10, 2, 10, 12), (10, 11, 16, 12.5),
            (10, 4, 16, 1), (16, 1, 14.5, 4.5), (16, 1, 12, 1),
        ]:
            stroke = box(math.hypot(x2-x1, y2-y1)+.4, 1, RELIEF, z=z-EMBED)
            angle = math.degrees(math.atan2(y2-y1, x2-x1))
            yield stroke.rotate((0,0,0), (0,0,1), angle).translate(((x1+x2)/2, (y1+y2)/2, 0))


def lid(m, jack_d=None):
    n,h,f=layout(m); w=P['pitch']-P['xy_gap']; t=P['lid_thickness']; z=P['tile_z']
    s=rr(w,h,4,t,z=z-t)
    for x,y in screw_positions(m):
        s=s.cut(cylinder(P['lid_screw_clearance_d'],t+2,x,y,z-t-1))
        s=s.cut(cq.Solid.makeCone(1.4,2.75,1.35,cq.Vector(x,y,z-1.35)))
    jack_d=P['jack_mount_d'] if jack_d is None else jack_d
    for x,y in jack_positions(m):
        s=s.cut(cylinder(jack_d,t+2,x,y,z-t-1))
    cy=m.get('control_y',16 if n==2 else 7)
    if 'hole' in m:
        s=s.cut(cylinder(m['hole'],t+2,0,cy,z-t-1))
    if m['kind']=='piezo':
        # Sound grille. A locating ring holds the nominal 14 mm top-ported
        # housing against the lid; adult secures it with flexible insulation-rated adhesive.
        for x,dy in ((0,0),(-3,0),(3,0),(0,-3),(0,3)):
            s=s.cut(cylinder(1.8,t+2,x,cy+dy,z-t-1))
        ring=cylinder(17.5,3.3,0,cy,z-t-3.15).cut(cylinder(14.5,4,0,cy,z-t-3.2))
        s=s.fuse(ring)
    return s.fuse(*markings(m)).clean()

def coupon():
    """One 1x1 actual-foot test with the exact same front two jack centers."""
    return lid(M[3]),shell(M[3])

def mounted_tile(m, body, cover, socket):
    tile = cq.Assembly(name=m['id'])
    tile.add(body, name='shell', color=cq.Color(.22, .27, .31))
    tile.add(cover, name='lid', color=cq.Color(.57, .68, .75))
    for port, (x, y) in zip(m['ports'], jack_positions(m)):
        # Partarium socket.panel sits at the underside of the bezel, +Z outward.
        tile.add(socket, name='jack_' + port, loc=cq.Location((x, y, P['tile_z'])))
    return tile


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out',type=Path,default=Path('exports'))
    p.add_argument('--only',choices=[m['id'] for m in M])
    p.add_argument('--wave',type=int,choices=(1,2),help='Keep only one family wave')
    args=p.parse_args(); d=args.out; d.mkdir(parents=True,exist_ok=True)
    export_joints(d)
    socket = cq.Assembly.importStep(str(ROOT/'hardware'/'dahszhi-2mm.step'))
    report=[]
    for m in M:
        if args.only and m['id']!=args.only: continue
        if args.wave and m.get('wave',1)!=args.wave: continue
        s,l=shell(m),lid(m)
        assert s.isValid() and l.isValid() and len(s.Solids())==len(l.Solids())==1,m['id']
        assert abs(s.intersect(l).Volume())<.001,m['id']
        for obj,suffix in [(s,'shell'),(l,'lid')]:
            cq.exporters.export(obj,str(d/f"{m['id']}_{suffix}.step"))
            printable=obj if suffix=='shell' else obj.translate((0,0,-obj.BoundingBox().zmin))
            cq.exporters.export(printable,str(d/f"{m['id']}_{suffix}.stl"),tolerance=.08,angularTolerance=.12)
        mounted_tile(m, s, l, socket).export(str(d/f"{m['id']}_assembly.step"))
        b=s.BoundingBox()
        report.append({'id':m['id'],'footprint_mm':[round(b.xlen,3),round(b.ylen,3)],'enclosure_top_z_mm':P['tile_z'],'port_xy_mm':jack_positions(m),'shell_lid_overlap_mm3':0,'jack_terminal_bottom_clearance_budget_mm':round(P['tile_z']-P['jack_below_top_budget']-P['floor_z'],2)})
    (d/'cad-checks.json').write_text(json.dumps(report,indent=2)+'\n')
    print('Exported and validated',len(report),'modules')
if __name__=='__main__': main()
