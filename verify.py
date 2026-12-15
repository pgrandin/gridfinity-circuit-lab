"""Dimensional CAD and mesh checks. Not a physical or electrical test."""
import json, math, struct, sys
from collections import Counter
from pathlib import Path
import cadquery as cq
from lab import M,P,box,cylinder,jack_positions,layout,lid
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

report={}
selected={m['id'] for m in json.loads((out/'cad-checks.json').read_text())}
for m in M:
    key=m['id']
    if key not in selected: continue
    s,l=[shape(out/f'{key}_{t}.step') for t in ('shell','lid')]
    assert all(a.isValid() and len(a.Solids())==1 for a in (s,l))
    assert s.intersect(l).Volume()<.001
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
    report[key]={'triangles':{t:closed_stl(out/f'{key}_{t}.stl') for t in ('shell','lid')},'mounted_sockets':len(positions),'bore_mm':P['jack_mount_d'],'bore_and_jack_enclosure_clear':True,'reimported_step_valid':True}
(out/'verification.json').write_text(json.dumps(report,indent=2)+'\n')
print('PASS:',len(report),'assemblies,',2*len(report),'closed STLs;',sum(len(m['ports']) for m in M if m['id'] in report),'jack envelopes.')
