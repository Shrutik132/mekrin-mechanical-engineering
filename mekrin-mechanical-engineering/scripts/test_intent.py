#!/usr/bin/env python3
"""Synthetic dimensional intent and conservative broad-phase regression fixtures."""
import copy, itertools, json, random, tempfile
from pathlib import Path
import build123d as b
from intent_check import measure
from audit_step import candidate_pairs,gap

def main():
    random.seed(974)
    for n in (1,5,80):
        boxes=[]
        for i in range(n):
            x=tuple(random.uniform(-30,30) for _ in range(3))
            boxes.append((x,tuple(v+random.uniform(0.1,12) for v in x)))
        for threshold in (0,.5,5):
            got=set(candidate_pairs(boxes,threshold))
            expected={(i,j) for i,j in itertools.combinations(range(n),2) if gap(boxes[i],boxes[j])<=threshold}
            assert got==expected,(got,expected)
    with tempfile.TemporaryDirectory() as t:
        d=Path(t)
        s=b.Solid.make_box(50,30,8)-b.Solid.make_cylinder(3,8,b.Plane(origin=(12,10,0)))
        model=d/"plate.step";b.export_step(s,model)
        spec=dict(schema_version=1,units="mm",kind="part",expected_occurrences=1,checks=[
            dict(id="width",type="extent",axis="x",value=50,tolerance=.05),
            dict(id="thickness",type="extent",axis="z",value=8,tolerance=.05),
            dict(id="hole",type="cylinder",diameter_mm=6,axis_point=[12,10,0],axis_direction=[0,0,1],diameter_tolerance_mm=.05,position_tolerance_mm=.05,angle_tolerance_deg=.1,min_span_mm=7.9),
            dict(id="hole_void",type="probe",point=[12,10,4],expect="void"),
            dict(id="wall_material",type="probe",point=[2,10,4],expect="material")])
        f=d/"intent.json";f.write_text(json.dumps(spec));r=measure(model,f);assert r["status"]=="CHECK_CLEAR",r
        for key,value in [("diameter_mm",7),("axis_point",[15,10,0]),("axis_direction",[1,0,0])]:
            q=copy.deepcopy(spec);q["checks"][2][key]=value;f.write_text(json.dumps(q));r=measure(model,f);assert r["status"]=="HOLD",r
        q=copy.deepcopy(spec);q["checks"][3]["point"]=[0,0,0];f.write_text(json.dumps(q));r=measure(model,f);assert r["status"]=="HOLD",r
        q=copy.deepcopy(spec);q["units"]="in";f.write_text(json.dumps(q));assert measure(model,f)["status"]=="BLOCKED"
    print("Intent and broad-phase regressions passed; checked feature size, axis placement, void/material, unit guard and candidate completeness.")
if __name__=="__main__":main()
