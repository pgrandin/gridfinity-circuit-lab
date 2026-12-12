"""Dimensional CAD and mesh checks. Not a physical or electrical test."""
import json, math, struct, sys
from collections import Counter
from pathlib import Path
import cadquery as cq
from lab import M,P,box,cylinder,jack_positions,layout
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
report={}
selected={m['id'] for m in json.loads((out/'cad-checks.json').read_text())}
for m in M:
    key=m['id']
    if key not in selected: continue
    s,l=[shape(out/f'{key}_{t}.step') for t in ('shell','lid')]
    assert all(a.isValid() and len(a.Solids())==1 for a in (s,l))
    assert s.intersect(l).Volume()<.001
    positions=jack_positions(m)
    assert math.dist(*positions[:2])==P['jack_pitch']
    for x,y in positions:
        proxy=cylinder(P['jack_nut_d'],P['jack_below_top_budget']-P['lid_thickness'],x,y,Z-P['jack_below_top_budget'])
        assert s.intersect(proxy).Volume()<.001,(key,x,y)
        bore=cylinder(8,3.1,x,y,Z-3.15)
        assert l.intersect(bore).Volume()<.001,(key,x,y)
    if 'control_envelope' in m:
        w,d,h=m['control_envelope']
        cy=m.get('control_y',16 if layout(m)[0]==2 else 7)
        z=Z-P['lid_thickness']
        ctrl=cylinder(w,h,0,cy,z-h) if m['kind'] in ('piezo','button','photo') else box(w,d,h,0,cy,z-h)
        assert s.intersect(ctrl).Volume()<.001 and l.intersect(ctrl).Volume()<.001,(key,'control')
        for x,y in positions:
            proxy=cylinder(P['jack_nut_d'],P['jack_below_top_budget']-P['lid_thickness'],x,y,Z-P['jack_below_top_budget'])
            assert ctrl.intersect(proxy).Volume()<.001,(key,'control/jack')
    if key=='power_9v':
        battery=box(26.5,48.5,17.5,0,4,7)
        assert s.intersect(battery).Volume()<.001
        assert battery.intersect(l).Volume()<.001
        for x,y in positions:
            terminal=cylinder(P['jack_nut_d'],P['jack_below_top_budget']-P['lid_thickness'],x,y,Z-P['jack_below_top_budget'])
            assert battery.intersect(terminal).Volume()<.001
        assert battery.intersect(box(16,12,12,0,16,Z-P['lid_thickness']-12)).Volume()<.001
    report[key]={'triangles':{t:closed_stl(out/f'{key}_{t}.stl') for t in ('shell','lid')},'bore_and_jack_enclosure_clear':True,'reimported_step_valid':True}
(out/'verification.json').write_text(json.dumps(report,indent=2)+'\n')
print('PASS:',len(report),'assemblies,',2*len(report),'closed STLs;',sum(len(m['ports']) for m in M if m['id'] in report),'jack envelopes.')
