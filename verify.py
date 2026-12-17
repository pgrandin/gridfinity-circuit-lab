"""Dimensional CAD and mesh checks. Not a physical or electrical test."""
import json, math, struct, sys
from collections import Counter
from pathlib import Path
import cadquery as cq
from lab import M,P,box,cylinder,jack_positions,layout,lid,screw_positions
from lab import (KEY_FITS, KEY_BOTTOM, KEY_TOP, SLOT_DEPTH, LIP, HEAD, MOUTH,
                 ROOT_Z, HOOK, HOOK_END, RELEASE, ARM_INSIDE,
                 joint_sites, at_site, installed_key)
from dahszhi import check_ports, LEGACY_BORE
out=Path(sys.argv[1]); Z=P['tile_z']
def shape(path):
    return cq.importers.importStep(str(path)).val()
def closed_stl(path):
    b=path.read_bytes(); n=struct.unpack_from('<I',b,80)[0]; assert len(b)==84+50*n
    c=Counter()
    for i in range(n):
        v=struct.unpack_from('<9f',b,84+50*i+12)
        pts=[tuple(round(x,5) for x in v[j:j+3]) for j in (0,3,6)]
        assert len(set(pts))==3,path
        for j in range(3): c[tuple(sorted((pts[j],pts[(j+1)%3])))]+=1
    assert set(c.values())=={2},(path,Counter(c.values()))
    return n
def verify_markings(m, cover):
    # Check the embossed faces on the exported part, including the extra
    # space taken by a button rim, knob or switch nut above its cutout.
    top = Z + .39
    assert abs(cover.BoundingBox().zmax - top) < .001
    faces = [face for face in cover.Faces() if face.BoundingBox().zmin > top-.001]
    count = len(''.join(m['label'].split())) + sum(map(len, m['ports']))
    count += {'power': 6, 'selector': 2, 'pot': 2, 'capacitor': 2,
              'npn': 1, 'resistor': 1, 'diode': 1}.get(m['kind'], 0)
    assert len(faces) == count, (m['id'], 'missing or joined markings', len(faces), count)

    _, length, _ = layout(m)
    limits = [(x,y,2.75) for x,y in screw_positions(m)]
    limits += [(x,y,P['jack_head_d']/2) for x,y in jack_positions(m)]
    if 'hole' in m or m['kind'] == 'piezo':
        trim = {'toggle': 4.7, 'power': 4.7, 'selector': 4.7,
                'button': 7.4, 'pot': 7.5, 'piezo': 3.9}
        cy = m.get('control_y', 16 if m.get('rows', 1)==2 else 7)
        limits.append((0, cy, max(trim.get(m['kind'], 0), m.get('hole', 0)/2)))

    for face in faces:
        b = face.BoundingBox()
        assert max(abs(b.xmin), abs(b.xmax)) <= (P['pitch']-P['xy_gap'])/2 - 1
        assert max(abs(b.ymin), abs(b.ymax)) <= length/2 - 1
        for x,y,r in limits:
            dx = max(0, b.xmin-x, x-b.xmax)
            dy = max(0, b.ymin-y, y-b.ymax)
            assert math.hypot(dx, dy) >= r+1, (m['id'], 'mark near hardware', x, y)


def verify_assembly(path, m, body, cover):
    # STEP readers may rename repeated leaves. Check each jack by its parent port.
    groups = {'jack_' + port: [] for port in m['ports']}
    for obj, name, loc, _ in cq.Assembly.importStep(str(path)):
        parts = name.split('/')
        if parts[1] in groups:
            groups[parts[1]].append(obj.moved(loc))
    for port, (x, y) in zip(m['ports'], jack_positions(m)):
        parts = groups['jack_' + port]
        assert len(parts) == 6 and all(s.isValid() for s in parts), (path, port)
        socket = cq.Compound.makeCompound(parts)
        b = socket.BoundingBox()
        assert math.dist((b.center.x, b.center.y, b.zmin, b.zmax), (x, y, Z-20, Z+3)) < .001
        assert all(socket.intersect(s).Volume() < .0001 for s in (cover, body)), (path, port)
        # Full bearing annuli must touch the top and bottom surfaces.
        for z, diameter in ((Z, P['jack_head_d']), (Z-P['lid_thickness'], 8.2)):
            bearing = cq.Face.makeFromWires(
                cq.Wire.makeCircle(diameter/2, (x,y,z), (0,0,1)),
                [cq.Wire.makeCircle(P['jack_mount_d']/2, (x,y,z), (0,0,1))])
            assert abs(socket.intersect(bearing).Area()-bearing.Area()) < .001, (path, port, z)

def key_checks():
    closed_stl(out/'joint_fit_plate.stl')
    keys = {}
    for fit in KEY_FITS:
        closed_stl(out/f'key_{fit}.stl')
        key = installed_key(shape(out/f'key_{fit}.step'))
        assert key.isValid() and len(key.Solids()) == 1
        b = key.BoundingBox()
        assert abs(b.zmin-KEY_BOTTOM) < .001 and abs(b.zmax-KEY_TOP) < .001
        assert b.zmin > 5 and b.zmax < Z-P['lid_thickness']
        keys[fit] = key
    return keys


def extraction_path():
    # Kinematic clearance check only. Estimate inward displacement along a
    # cantilever at the highest point of the barb. Deflection increases
    # toward the tabs. This does not predict force, fatigue or springback.
    t = (ROOT_Z-HOOK_END)/(ROOT_Z-KEY_BOTTOM)
    travel = RELEASE * t*t*(3-t)/2
    assert HOOK-travel < MOUTH/2-.1
    assert RELEASE < ARM_INSIDE-.1
    # Bound the entire compressed key, including the two retaining wings,
    # throughout its straight path from below. Both lids remain installed.
    c = min(KEY_FITS.values())
    outer = P['xy_gap']/2 + SLOT_DEPTH - c
    inner = P['xy_gap']/2 + LIP + c
    width = max(MOUTH/2-c, HOOK-travel)*2
    h = KEY_TOP+40
    spine = box(2*outer,width,h,0,0,-40)
    wings = [box(outer-inner, HEAD-2*c, h, sign*(outer+inner)/2, 0, -40)
             for sign in (-1,1)]
    # Two 2.4 x 1.1 mm tips approach from below. Allow for travel from
    # outside the grip beads to the squeezed position and back out.
    tool = box(2.4,10.2,27.7,0,0,-20)
    return spine.fuse(*wings, tool).clean()


def check_joint(m, body, cover, keys, path):
    sites = list(joint_sites(m))
    assert len(sites) == 2*layout(m)[0] + 2
    for site in sites:
        label = (m['id'], site)
        sweep = at_site(path,site)
        assert body.intersect(sweep).Volume() < .001, label
        assert cover.intersect(sweep).Volume() < .001, label
        assert body.intersect(at_site(keys['snug'],site)).Volume() < .001, label
        key = at_site(keys['loose'],site)
        # Pulling an unsqueezed key engages the ledge. Pushing inward hits
        # the lid. Separating or shifting the pair hits the side lips.
        assert body.intersect(key.translate((0,0,-1))).Volume() > 1, label
        assert cover.intersect(key.translate((0,0,.5))).Volume() > 1, label
        for offset in ((.6,0,0), (0,.6,0), (0,-.6,0)):
            moved = at_site(keys['loose'].translate(offset), site)
            assert body.intersect(moved).Volume() > 1, (label, offset)
    return len(sites)


def verify_block():
    # One 1x2 and two 1x1s fill a 2x2 grid. Close the loop with three
    # keys, including a transverse key between the two smaller boxes.
    p = P['pitch']/2
    demo = cq.Assembly(name='circuit_block')
    obstacles = []
    for name,x,y in [('power_9v',-p,0), ('resistor_1k',p,-p), ('led_red',p,p)]:
        tile = cq.Assembly.importStep(str(out/f'{name}_assembly.step'))
        demo.add(tile, name=name, loc=cq.Location((x,y,0)))
        obstacles.extend(shape(out/f'{name}_{part}.step').translate((x,y,0))
                         for part in ('shell','lid'))
    for i,site in enumerate([(0,-p,0), (0,p,0), (p,0,90)]):
        key = at_site(keys['standard'],site)
        path = at_site(key_path, site)
        assert all(path.intersect(obj).Volume()<.001 for obj in obstacles)
        assert all(key.intersect(obj).Volume()<.001 for obj in obstacles)
        demo.add(key, name=f'key_{i}', color=cq.Color(1,.4,.05))
        obstacles.append(key)
    demo.export(str(out/'circuit_block.step'))


keys=key_checks()
key_path=extraction_path()
report={}
selected={m['id'] for m in json.loads((out/'cad-checks.json').read_text())}
for m in M:
    key=m['id']
    if key not in selected: continue
    s,l=[shape(out/f'{key}_{t}.step') for t in ('shell','lid')]
    assert all(a.isValid() and len(a.Solids())==1 for a in (s,l))
    assert s.intersect(l).Volume()<.001
    verify_markings(m, l)
    sites=check_joint(m,s,l,keys,key_path)
    check_ports(m, s, l, lid(m, LEGACY_BORE), P['jack_mount_d'])
    verify_assembly(out/f'{key}_assembly.step', m, s, l)
    positions=jack_positions(m)
    assert math.dist(*positions[:2])==P['jack_pitch']
    if 'control_envelope' in m:
        w,d,h=m['control_envelope']
        cy=m.get('control_y',16 if layout(m)[0]==2 else 7)
        z=Z-P['lid_thickness']
        ctrl=cylinder(w,h,0,cy,z-h) if m['kind'] in ('piezo','button','photo') else box(w,d,h,0,cy,z-h)
        assert s.intersect(ctrl).Volume()<.001 and l.intersect(ctrl).Volume()<.001,(key,'control')
    if key=='power_9v':
        battery=box(26.5,48.5,17.5,0,4,7)
        assert s.intersect(battery).Volume()<.001
        assert battery.intersect(l).Volume()<.001
        assert battery.intersect(ctrl).Volume()<.001
    print('Verified', key, flush=True)
    report[key]={'key_slots':sites,'triangles':{t:closed_stl(out/f'{key}_{t}.stl') for t in ('shell','lid')},'mounted_sockets':len(positions),'bore_mm':P['jack_mount_d'],'bore_and_jack_enclosure_clear':True,'reimported_step_valid':True}
if {'power_9v','resistor_1k','led_red'} <= selected:
    verify_block()
(out/'verification.json').write_text(json.dumps(report,indent=2)+'\n')
print('PASS:',len(report),'assemblies,',2*len(report),'closed STLs;',sum(len(m['ports']) for m in M if m['id'] in report),'jack envelopes.')
