"""Reimport delivered meshes and compare replacement to its released lid."""
import json, struct, sys
from collections import Counter
from pathlib import Path
import cadquery as cq
from lab import M, lid, shell
from dahszhi import check_ports, LEGACY_BORE

def stl_faces(path):
    data=path.read_bytes()
    n=struct.unpack_from('<I',data,80)[0]
    assert n>0 and len(data)==84+n*50,path
    edges=Counter()
    for i in range(n):
        v=struct.unpack_from('<9f',data,84+50*i+12)
        pts=[tuple(round(a,5) for a in v[j:j+3]) for j in (0,3,6)]
        assert len(set(pts))==3,path
        for j in range(3):
            edges[tuple(sorted((pts[j],pts[(j+1)%3])))]+=1
    assert set(edges.values())=={2},path
    return n

def main():
    d=Path(sys.argv[1]); report=json.loads((d/'fit-checks.json').read_text())
    all_files={}
    for path in sorted(d.glob('*.stl')):
        step=cq.importers.importStep(str(path.with_suffix('.step'))).val()
        assert step.isValid() and len(step.Solids())==1,path
        all_files[path.name]=stl_faces(path)
        if path.stem.endswith('_lid'):
            m=next(m for m in M if path.stem==m['id']+'_lid')
            check_ports(m,shell(m),step,lid(m,LEGACY_BORE),report['design_bore_mm'])
    expected = {m['id'] + '_lid.stl' for m in report['modules']}
    if 'resistor_1k_lid.stl' in expected:
        expected.add('resistor_1k_unchanged_shell.stl')
    expected.add('Dahszhi_fit_gauge_3p8_to_7p2.stl')
    assert set(all_files) == expected
    print('PASS:',len(all_files),'closed STLs; reimport STEP and mount witnesses.')
    (d/'delivery-checks.json').write_text(json.dumps(all_files,indent=2)+'\n')
if __name__=='__main__': main()
