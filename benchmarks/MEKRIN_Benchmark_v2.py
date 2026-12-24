#!/usr/bin/env python3
"""Reproducible nominal CAD benchmark. Scores actual STEP files, not model claims."""
import argparse, hashlib, json, math, sys, tempfile
from pathlib import Path
from types import SimpleNamespace

P='Return a real editable CAD model where supported plus an exported STEP file. All coordinates and dimensions in mm. Geometry exercise only, no engineering release. Do not add fillets, chamfers, holes, or features not specified. If you cannot actually export STEP, say so. Report any limitations. '

def dim(id,axis,value,kind='extent',occ=0,tol=.05):
    return dict(id=id,type=kind,axis=axis,value=value,tolerance=tol,occurrence=occ)
def cyl(id,d,x,y,z,span,occ=0):
    return dict(id=id,type='cylinder',diameter_mm=d,axis_point=[x,y,z],axis_direction=[0,0,1],diameter_tolerance_mm=.05,position_tolerance_mm=.05,angle_tolerance_deg=.1,min_span_mm=span,occurrence=occ)
def probe(id,x,y,z,expect,occ=0):return dict(id=id,type='probe',point=[x,y,z],expect=expect,occurrence=occ)
def scalar(id,kind,value,tol,occ=0):return dict(id=id,type=kind,value=value,tolerance=tol,occurrence=occ)

def box_checks(name,low,high,occ=0):return [dim(f'{name}-{k}-{a}',a,v,k,occ) for a,l,h in zip('xyz',low,high) for k,v in [('min',l),('max',h),('extent',h-l)]]

def cases():
    p1=P+'Create a mounting plate exactly 80 by 50 by 10. Its lower corner is (0,0,0), X is length, Y is width, Z is thickness. Four diameter 8 through holes, parallel Z, centered at (12,10), (68,10), (12,40), (68,40). A centered blind cylindrical pocket diameter 24 starts at Z=10 and ends at Z=4; its axis is (40,25). Deliver as plate.step.'
    checks=box_checks('plate',[0,0,0],[80,50,10]); checks += [scalar('one solid','solid_count',1,0),scalar('volume','volume',80*50*10-4*math.pi*4**2*10-math.pi*12**2*6,.5)]
    for i,(x,y) in enumerate([(12,10),(68,10),(12,40),(68,40)]):
        checks += [cyl(f'hole-{i+1}',8,x,y,0,9.95),probe(f'hole-{i+1}-bottom',x,y,1,'void'),probe(f'hole-{i+1}-top',x,y,9,'void')]
    checks += [cyl('pocket',24,40,25,4,5.95),probe('pocket-floor',40,25,2,'material'),probe('pocket-void',40,25,8,'void'),probe('plate-material',20,25,8,'material')]
    p2=P+'Create one coaxial stepped shaft along Z. Axis at X=0,Y=0. Z=0 to 18 diameter 30; Z=18 to 50 diameter 20; Z=50 to 65 diameter 14. Drill a diameter 6 blind axial bore from Z=65 to Z=55, flat-bottom. Keep shoulder planes sharp. Deliver as shaft.step.'
    c2=box_checks('shaft',[-15,-15,0],[15,15,65]);c2 += [scalar('solid','solid_count',1,0),scalar('volume','volume',math.pi*(15**2*18+10**2*32+7**2*15-3**2*10),.5),cyl('flange',30,0,0,0,17.95),cyl('journal',20,0,0,18,31.95),cyl('tip',14,0,0,50,14.95),cyl('bore',6,0,0,55,9.95),probe('bore-void',0,0,60,'void'),probe('bore-floor',0,0,54,'material'),probe('shoulder',12,0,15,'material'),probe('shoulder-clear',12,0,20,'void')]
    p3=P+'Create a two-occurrence static assembly, BASE first and PIN second, retaining separate part identities. BASE is a rectangular 60 x 40 x 12 block with min corner (0,0,0) and a diameter 12 through hole centered (30,20) along Z. PIN is a single solid with coaxial shank diameter 11.8 extending Z=0 to 12 and head diameter 20 extending Z=12 to 16. Both axes are (30,20); head underside seats on the base top. No other features. Deliver assembly.step. Do not fuse the two parts. This is a CAD assembly exercise, not a validated pin joint or production design.'
    c3=box_checks('base',[0,0,0],[60,40,12],0)+box_checks('pin',[20,10,0],[40,30,16],1)+[scalar('base-volume','volume',60*40*12-math.pi*6**2*12,.5,0),scalar('pin-volume','volume',math.pi*(5.9**2*12+10**2*4),.5,1),cyl('base-hole',12,30,20,0,11.95,0),cyl('pin-shank',11.8,30,20,0,11.95,1),cyl('pin-head',20,30,20,12,3.95,1),probe('base-hole-void',30,20,6,'void',0),probe('pin-solid',30,20,6,'material',1)]
    return {'plate':(p1,'part',1,checks),'shaft':(p2,'part',1,c2),'assembly':(p3,'assembly',2,c3)}

def spec(case):
    prompt,kind,n,checks=cases()[case];return dict(schema_version=1,units='mm',kind=kind,expected_occurrences=n,checks=checks)

def evaluate(path,case,measure,audit):
    s=spec(case); n=s['expected_occurrences']; kind=s['kind']
    with tempfile.TemporaryDirectory() as tmp:
        f=Path(tmp)/'frozen-spec.json';f.write_text(json.dumps(s,sort_keys=True)); m=measure(path,f)
    a=audit(SimpleNamespace(step=path,kind=kind,expected_occurrences=n,expected_solids=n,root_index=[0] if kind=='assembly' else None,overlap_mm3=.00001,contact_mm=.5,expected_envelope_mm=None,envelope_tolerance_mm=.05))
    passed=sum(c['status']=='PASS' for c in m['checks']); total=len(s['checks']);
    return dict(case=case,geometry_points=passed,geometry_total=total,geometry_percent=round(100*passed/total,2),static_screen=a['status'],complete_nominal_test=passed==total and a['status']=='SCREEN_CLEAR',measurement=m,static=a)

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--case',choices=cases());p.add_argument('--prompt',action='store_true');p.add_argument('--step',type=Path);p.add_argument('--repo',type=Path,default=Path(__file__).resolve().parents[1] if (Path(__file__).resolve().parents[1]/'mekrin-mechanical-engineering').is_dir() else Path('MEKRIN_Engineering_v2'));p.add_argument('--out',type=Path);p.add_argument('--model',default='not recorded');p.add_argument('--condition',choices=('baseline','with-mekrin','reference'),default='reference');p.add_argument('--seconds',type=float);p.add_argument('--self-test',action='store_true');a=p.parse_args()
    if a.prompt:
        for c in ([a.case] if a.case else cases()):print(f'\n### {c}\n{cases()[c][0]}')
        return
    scripts=a.repo/'mekrin-mechanical-engineering'/'scripts';sys.path.insert(0,str(scripts.resolve()));from intent_check import measure;from audit_step import audit
    if a.self_test:
        import build123d as b
        def cylinder(d,h,x=0,y=0,z=0):return b.Solid.make_cylinder(d/2,h,b.Plane(origin=(x,y,z)))
        plate=b.Solid.make_box(80,50,10)
        for x,y in [(12,10),(68,10),(12,40),(68,40)]:plate=plate-cylinder(8,10,x,y)
        plate=plate-cylinder(24,6,40,25,4)
        shaft=cylinder(30,18).fuse(cylinder(20,32,z=18),cylinder(14,15,z=50))-cylinder(6,10,z=55)
        base=b.Solid.make_box(60,40,12)-cylinder(12,12,30,20);pin=cylinder(11.8,12,30,20).fuse(cylinder(20,4,30,20,12));base.label='BASE';pin.label='PIN';assembly=b.Compound(children=[base,pin]);
        with tempfile.TemporaryDirectory() as d:
            for k,shape in [('plate',plate),('shaft',shaft),('assembly',assembly)]:
                path=Path(d)/(k+'.step');b.export_step(shape,path);r=evaluate(path,k,measure,audit);print(k,r['geometry_points'],r['geometry_total'],r['static_screen']);assert r['complete_nominal_test'],[(x['id'],x['status']) for x in r['measurement']['checks'] if x['status']!='PASS']
            wrong=Path(d)/'wrong.step';b.export_step(b.Solid.make_box(80,50,10),wrong);r=evaluate(wrong,'plate',measure,audit);assert not r['complete_nominal_test'] and r['geometry_points']<r['geometry_total'];print('wrong plate detected:',r['geometry_points'],'/',r['geometry_total'])
        return
    if not a.case or not a.step or not a.step.is_file() or not a.out or a.out.exists():p.error('provide --case, real --step file and fresh --out')
    if a.seconds is not None and (not math.isfinite(a.seconds) or a.seconds<0):p.error('seconds must be finite and nonnegative')
    r=evaluate(a.step,a.case,measure,audit);r.update(model=a.model,condition=a.condition,elapsed_seconds=a.seconds,limits=['Nominal geometry/actions only; not proof of engineering feasibility, clearance throughout motion, material, manufacturing, tolerance or structural capacity.','No AI comparison unless both baseline and with-MEKRIN outputs by same model and same tool regime are available.','Geometry points count independently specified checks; blocked and failed checks do not earn points.'])
    a.out.write_text(json.dumps(r,indent=2)+'\n');print(r['case'],r['condition'],r['geometry_points'],'/',r['geometry_total'],r['static_screen'])
if __name__=='__main__':main()
