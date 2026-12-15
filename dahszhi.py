"""B0CTKCQX5J replacement lids and fit gauge, in mm. No measured mount OD assumed."""
import argparse, json, math
from pathlib import Path
import cadquery as cq
from lab import M, P, lid, shell, box, rr, cylinder, raised, jack_positions

PART = "B0CTKCQX5J"
LEGACY_BORE = 8.2  # Electro-PJP 228-4
FACE_OD_REPORTED = P["jack_head_d"]  # overall, not a claim about the bearing land
OVERALL_L_REPORTED = 23.0
PILOT_D = 3.0  # intentionally undersized locating hole; drill to the hardware
SIZES = (3.8,4.0,4.2,4.4,4.6,4.8,5.0,5.2,5.4,5.6,5.8,6.0,6.2,6.4,6.6,6.8,7.0,7.2)
LID_T = P['lid_thickness']
Z = P['tile_z']
LOW = Z - LID_T
NUT_TOOL_D = 12.0  # tool with lid removed
NUT_INSTALLED_D = P['jack_nut_d']  # conservative in-shell witness; measure the real nut
NUT_TOOL_DEPTH = 7.0  # local access below lid, before wiring
WIRE_D = 10.0
WIRE_DEPTH = P['jack_below_top_budget']  # same conservative envelope used by released tiles

def gauge():
    g=rr(96,49,2.0,LID_T)
    holes=[]; labels=[]
    for i,d in enumerate(SIZES):
        x=(i%6-2.5)*15; y=(i//6-1)*15
        holes.append(cylinder(d,LID_T+2,x,y+2,-1))
        labels.extend(raised(f'{d:.1f}',2.5,x,y-4.5,LID_T).Solids())
    g=g.cut(*holes).fuse(*labels).clean()
    assert g.isValid() and len(g.Solids())==1
    for i,d in enumerate(SIZES):
        x=(i%6-2.5)*15; y=(i//6-1)*15+2
        assert g.intersect(cylinder(d-.05,LID_T,x,y,0)).Volume()<1e-6
        cut=g.intersect(cylinder(d+.3,LID_T,x,y,0)).Volume()
        assert abs(cut-math.pi*((d+.3)**2-d*d)*LID_T/4)<1e-4
    return g

def save(s,path,offset=0.0):
    cq.exporters.export(s,str(path.with_suffix('.step')))
    cq.exporters.export(s.translate((0,0,offset)),str(path.with_suffix('.stl')),
                        tolerance=.065,angularTolerance=.12)

def check_ports(m,s,l,old,d):
    key=m['id']; eps=1e-5
    assert l.isValid() and len(l.Solids())==1,key
    assert l.intersect(s).Volume()<eps,key
    for x,y in jack_positions(m):
        assert l.intersect(cylinder(d-.05,LID_T,x,y,LOW)).Volume()<eps,key
        ring=l.intersect(cylinder(FACE_OD_REPORTED,LID_T,x,y,LOW)).Volume()
        assert abs(ring-math.pi*(FACE_OD_REPORTED**2-d*d)*LID_T/4)<1e-3,key
        # Face sits above lid; no clashes with raised lettering inside listed OD.
        assert l.intersect(cylinder(FACE_OD_REPORTED,.5,x,y,Z)).Volume()<eps,key
        # Install the jack nut while the lid is off; conservative in-place
        # nut and dressed wire witnesses must also clear the shell once assembled.
        local=cylinder(NUT_TOOL_D,NUT_TOOL_DEPTH,x,y,LOW-NUT_TOOL_DEPTH)
        wiring=cylinder(WIRE_D,WIRE_DEPTH-LID_T,x,y,Z-WIRE_DEPTH)
        nut=cylinder(NUT_INSTALLED_D,NUT_TOOL_DEPTH,x,y,LOW-NUT_TOOL_DEPTH)
        assert l.intersect(local).Volume()<eps,(key,x,y,'tool, lid off')
        assert all(s.intersect(a).Volume()<eps and l.intersect(a).Volume()<eps
                   for a in (nut,wiring)),(key,x,y,'installed jack/nut')
        if 'control_envelope' in m:
            w,h,depth=m['control_envelope']; cy=m.get('control_y',16 if m.get('rows',1)==2 else 7)
            ctrl=cylinder(w,depth,0,cy,LOW-depth) if m['kind'] in ('piezo','button','photo') else box(w,h,depth,0,cy,LOW-depth)
            assert all(ctrl.intersect(a).Volume()<eps for a in (local,wiring)),(key,x,y,'control')
        if key=='power_9v':
            battery=box(26.5,48.5,17.5,0,4,7)
            assert all(battery.intersect(a).Volume()<eps for a in (local,wiring)),(key,'battery')
    count=len(jack_positions(m))
    assert abs(l.Volume()-old.Volume()-count*math.pi/4*(LEGACY_BORE**2-d*d)*LID_T)<.002,key
    assert old.cut(l).Volume()<eps,key  # no geometry removed from existing lid
    for x,y in jack_positions(m):   # exactly reproduce original after boring back to its diameter
        l=l.cut(cylinder(LEGACY_BORE,LID_T+2,x,y,LOW-1))
    assert l.cut(old).Volume()+old.cut(l).Volume()<eps,key
    return count

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out',type=Path,default=Path('dahszhi-exports'))
    p.add_argument('--only',choices=[m['id'] for m in M])
    g=p.add_mutually_exclusive_group()
    g.add_argument('--pilot',action='store_true',help='3 mm pilot lids; drill to fit')
    g.add_argument('--bore',type=float,help='Measured best-fitting coupon size; 3.8–7.2 mm')
    args=p.parse_args()
    d = PILOT_D if args.pilot else (args.bore if args.bore is not None else P['jack_mount_d'])
    if args.bore is not None and not SIZES[0]<=d<=SIZES[-1]:
        p.error('bore outside the validated gauge range; confirm bearing land before enlarging')
    out=args.out; out.mkdir(parents=True,exist_ok=True)
    save(gauge(),out/'Dahszhi_fit_gauge_3p8_to_7p2')
    audit={'part':PART,'design_bore_mm':d, 'fit_status':'drill-to-fit pilot' if d==PILOT_D else 'trial bore, not physically verified',
           'plate_thickness_mm':LID_T,'tool_access_d_lid_off_mm':NUT_TOOL_D,'installed_nut_witness_d_mm':NUT_INSTALLED_D,'conservative_wiring_depth_mm':WIRE_DEPTH,
           'envelope_floor_margin_mm':Z-WIRE_DEPTH-P['floor_z'],'modules':[]}
    for m in M:
        if args.only and args.only!=m['id']: continue
        s=shell(m); old=lid(m,LEGACY_BORE); l=lid(m,d)
        count=check_ports(m,s,l,old,d)
        # End-of-range witness: CAD retains top seat and clearances even at max opening.
        if d!=SIZES[-1]:
            check_ports(m,s,lid(m,SIZES[-1]),old,SIZES[-1])
        save(l,out/(m['id']+'_lid'),-l.BoundingBox().zmin)
        if m['id']=='resistor_1k':
            save(s,out/'resistor_1k_unchanged_shell')
        audit['modules'].append({'id':m['id'],'jack_count':count,'jack_centers_mm':jack_positions(m)})
    (out/'fit-checks.json').write_text(json.dumps(audit,indent=2)+'\n')
    print('Checked',len(audit['modules']),'lids;',sum(m['jack_count'] for m in audit['modules']),'jack sites.')
if __name__=='__main__': main()
