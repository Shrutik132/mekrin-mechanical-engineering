#!/usr/bin/env python3
"""Measure specified functional features on reopened STEP B-reps. No automatic drawing or certification."""
import argparse, hashlib, json, math, sys
from pathlib import Path

def sha(p):
    h=hashlib.sha256()
    with p.open("rb") as f:
        for block in iter(lambda:f.read(1024*1024),b""):h.update(block)
    return h.hexdigest()

def num(x,lo=None):
    if isinstance(x,bool) or not isinstance(x,(int,float)) or not math.isfinite(x):raise ValueError("finite number required")
    if lo is not None and x<lo:raise ValueError("value below minimum")
    return float(x)
def vec(x):
    if not isinstance(x,list) or len(x)!=3:raise ValueError("three numeric coordinates required")
    return tuple(num(v) for v in x)
def norm(x):return math.sqrt(sum(v*v for v in x))
def unit(x):
    n=norm(x)
    if not n:raise ValueError("zero direction")
    return tuple(v/n for v in x)
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def line_distance(point,origin,direction):
    delta=sub(point,origin);t=dot(delta,direction)
    return norm(tuple(x-t*y for x,y in zip(delta,direction)))

def measure(step,spec_path):
    report=dict(audit_type="mekrin-intent-check",schema_version=1,source=step.name,source_sha256=sha(step),spec_sha256=sha(spec_path),
                checks=[],errors=[],limitations=["Measures only explicitly specified nominal features on reopened geometry; no automatic design intent inference or physical fit proof",
                 "Cylinder checks measure analytic cylindrical surfaces, not hole type or complete through-void; pair with specified material/void probes",
                 "Point probes sample material/void only, not the whole volume; specify points away from boundaries",
                 "Coordinates in verified model datum and mm; spec must be independently derived from requirements, not fitted to the generated shape"])
    try:
        import build123d as b
        from OCP.BRepAdaptor import BRepAdaptor_Surface
        from OCP.GeomAbs import GeomAbs_Cylinder
        spec=json.loads(spec_path.read_text())
        if spec.get("schema_version")!=1 or spec.get("units")!="mm":raise ValueError("use schema_version 1, units mm")
        sh=b.import_step(str(step));kind=spec.get("kind")
        groups=[sh] if kind=="part" else list(sh.children) if kind=="assembly" else None
        if groups is None:raise ValueError("kind part/assembly required")
        exp=spec.get("expected_occurrences")
        if not isinstance(exp,int) or isinstance(exp,bool) or exp<1 or len(groups)!=exp:raise ValueError(f"expected occurrence count mismatch: actual {len(groups)}")
        check_list=spec.get("checks")
        if not isinstance(check_list,list) or not check_list:raise ValueError("nonempty independently specified checks required")
        if any(not isinstance(g,dict) for g in check_list):raise ValueError("checks must be objects")
        ids=[x.get("id") for x in check_list]
        if any(not isinstance(i,str) or not i.strip() for i in ids) or len(set(ids))!=len(ids):raise ValueError("unique nonempty check IDs required")
        cache={}
        for c in check_list:
            r={"id":c["id"],"type":c.get("type"),"expected":c,"status":"BLOCKED"}
            try:
                idx=c.get("occurrence",0)
                if not isinstance(idx,int) or isinstance(idx,bool) or not 0<=idx<len(groups):raise ValueError("invalid occurrence index")
                s=groups[idx]
                if idx not in cache:cache[idx]={"bbox":s.bounding_box(),"solids":list(s.solids()),"cylinders":None}
                data=cache[idx];mode=c.get("type")
                if mode in {"extent","min","max","volume","solid_count"}:
                    if mode in {"extent","min","max"}:
                        axis=c.get("axis")
                        if axis not in ("x","y","z"):raise ValueError("axis x/y/z required")
                        actual=float(getattr({"extent":data["bbox"].size,"min":data["bbox"].min,"max":data["bbox"].max}[mode],axis.upper()))
                    elif mode=="volume":actual=float(sum(q.volume for q in data["solids"]))
                    else:actual=len(data["solids"])
                    target=num(c.get("value"));tol=num(c.get("tolerance",0),0)
                    ok=abs(actual-target)<=tol+1e-9
                    r.update(actual=actual,error=actual-target,status="PASS" if ok else "FAIL")
                elif mode=="cylinder":
                    if data["cylinders"] is None:
                        surfaces=[]
                        for f in s.faces():
                            a=BRepAdaptor_Surface(f.wrapped)
                            if a.GetType()!=GeomAbs_Cylinder:continue
                            cy=a.Cylinder();ax=cy.Axis();length=abs(a.LastVParameter()-a.FirstVParameter())
                            if not math.isfinite(length):continue
                            surfaces.append(dict(diameter_mm=2*cy.Radius(),axis_point=tuple(ax.Location().Coord()),axis_direction=unit(tuple(ax.Direction().Coord())),axial_span_mm=length))
                        data["cylinders"]=surfaces
                    want_d=num(c.get("diameter_mm"),0);want_point=vec(c.get("axis_point"));want_vec=unit(vec(c.get("axis_direction")))
                    dt=num(c.get("diameter_tolerance_mm"),0);pt=num(c.get("position_tolerance_mm"),0);at=num(c.get("angle_tolerance_deg"),0)
                    ml=num(c.get("min_span_mm",0),0)
                    candidates=[]
                    for cy in data["cylinders"]:
                        pos=line_distance(want_point,cy["axis_point"],cy["axis_direction"])
                        angle=math.degrees(math.acos(min(1,max(0,abs(dot(want_vec,cy["axis_direction"]))))))
                        de=abs(cy["diameter_mm"]-want_d)
                        hit=de<=dt+1e-9 and pos<=pt+1e-9 and angle<=at+1e-9 and cy["axial_span_mm"]>=ml-1e-9
                        candidates.append(dict(**cy,diameter_error_mm=de,axis_offset_mm=pos,axis_angle_deg=angle,match=hit))
                    candidates.sort(key=lambda x:(not x["match"],x["axis_offset_mm"],x["diameter_error_mm"],x["axis_angle_deg"]))
                    match=next((v for v in candidates if v["match"]),None)
                    r.update(actual=match or (candidates[0] if candidates else None),candidate_count=len(candidates),status="PASS" if match else "FAIL")
                elif mode=="probe":
                    pt=vec(c.get("point"));want=c.get("expect")
                    if want not in ("material","void"):raise ValueError("expect material/void")
                    guard=num(c.get("boundary_guard_mm",0.0001),0)
                    vertex=b.Vertex(*pt)
                    # Distances to actual boundary faces reject ambiguous samples.
                    distance=min((float(f.distance_to(vertex)) for q in data["solids"] for f in q.faces()),default=math.inf)
                    if not math.isfinite(distance) or distance<=guard:
                        raise ValueError("point on/near boundary or no solid; supply robust interior sample")
                    actual="material" if any(q.is_inside(pt,1e-7) for q in data["solids"]) else "void"
                    r.update(actual=actual,boundary_distance_mm=distance,status="PASS" if actual==want else "FAIL")
                else:raise ValueError("unknown check type")
            except Exception as exc:r["error"]=str(exc)
            report["checks"].append(r)
        report["status"]="CHECK_CLEAR" if all(q["status"]=="PASS" for q in report["checks"]) else "HOLD"
    except Exception as exc:
        report["errors"].append(str(exc));report["status"]="BLOCKED"
    return report

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("step",type=Path);p.add_argument("--spec",type=Path,required=True);p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    if not a.step.is_file() or not a.spec.is_file() or a.output.exists():p.error("existing STEP/spec and fresh output path required")
    r=measure(a.step,a.spec);a.output.write_text(json.dumps(r,indent=2,allow_nan=False)+"\n")
    print(r["status"],"—",sum(x["status"]=="PASS" for x in r["checks"]),"/",len(r["checks"]),"specified checks PASS; not certification.")
    return 0 if r["status"]=="CHECK_CLEAR" else 1 if r["status"]=="HOLD" else 2
if __name__=="__main__":sys.exit(main())
