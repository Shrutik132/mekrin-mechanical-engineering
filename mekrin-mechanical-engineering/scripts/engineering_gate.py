#!/usr/bin/env python3
"""Evidence-record gate. Python >=3.10, standard library only. NOT an engineering certifier."""
import argparse
import hashlib
import json
import re
import sys
import tempfile
from pathlib import Path

GATES = {
    "requirements": "Requirements, units, loads, environment, interfaces, constraints, acceptance criteria and assumptions defined",
    "catalogue_parts": "Exact manufacturer/SKU, interfaces, ratings, CAD provenance, regional availability and source verified",
    "material": "Material grade, condition, properties, process availability and suitability justified",
    "geometry": "All expected solids, real dimensions, positive valid geometry, identities, units and native/export readback verified",
    "static_interference": "Whole assembly and internal multi-solid interferences checked; every exceptional pair documented and no unresolved clash",
    "physical_mounting": "Grounded restraint/load-path graph, actual fasteners/retainers, interface fits and mounting verified",
    "kinematics": "Degrees of freedom, joint closure, actuator limits, stroke/speed/force and range verified",
    "dynamic_clearance": "Full-path clearance, swept envelopes, tolerance/deflection and critical poses verified; sampling alone is insufficient for continuous proof",
    "tolerances": "Functional fits, stack-ups, dimensions, surface condition and measurement plan verified",
    "installation": "Tool/insertion/assembly/service access and installed interfaces verified",
    "engineering_performance": "Applicable loads, failure modes, calculations, margins, simulation/physical test evidence and limitations reviewed",
    "manufacturing": "Actual process, stock, tooling/fixtures, geometry, tolerances, feasibility and inspection reviewed",
    "safety_and_standards": "Applicable region, standards, failure states, safety and qualified review/testing needs recorded and satisfied for scope",
    "drawings_bom": "Current-revision functional drawings, dimensions, tolerances, title block and BOM verified",
    "revision_exports": "Source, revision, delivered artifacts, reopen/readback and regression evidence match",
}
STATUSES = {"PASS", "FAIL", "NOT_RUN", "BLOCKED", "NOT_APPLICABLE"}
FLAGS = ("motion","purchased","interfaces","multi_body","performance","drawings")
STAGES = ("cad","engineering","manufacturing")
CAD_REQUIRED = {"requirements","catalogue_parts","material","geometry","static_interference","physical_mounting","kinematics","revision_exports"}
ACTIONS = {
 "requirements":"Extract explicit requirements; infer only bounded noncritical assumptions; ask only for critical missing inputs.",
 "catalogue_parts":"Find actual manufacturer/SKU and document dimensions, ratings, and sourcing; use purchased geometry or verified envelopes.",
 "material":"Select grade and process, confirm documented properties and local stock where relevant.",
 "geometry":"Build, export, reopen, measure functional dimensions and audit actual solid validity and hierarchy.",
 "static_interference":"Screen all fixed/moving/internal pairs; correct real overlap and rerun.",
 "physical_mounting":"Build/review the attachment graph; inspect bolts, seats, retaining features and load paths.",
 "kinematics":"Solve actual native or reconstructed joint model; check independent and redundant DOFs, limits and actuator travel.",
 "dynamic_clearance":"Check full swept/conservative path and critical configurations; do not claim continuous from sampling.",
 "tolerances":"Calculate fits and stack-ups from functional interfaces and process capability.",
 "installation":"Check assembly sequence, accessible fasteners, tools and service clearance.",
 "engineering_performance":"Calculate applicable loads/failure modes; inspect real solver/test evidence if necessary.",
 "manufacturing":"Review process features and tooling, stock, tolerances and inspection; redesign as needed.",
 "safety_and_standards":"Identify hazards and jurisdiction; verify relevant current sources and review/test needs.",
 "drawings_bom":"Generate and inspect current-revision production-specific drawings and make/buy BOM.",
 "revision_exports":"Reopen intended deliverables, compare revision and geometry and retain hashes."
}
def digest(path):
    h=hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

def applicability(gate, scope, version=2):
    # Unknown remains applicable (pending), not a convenient N/A.
    kind=scope.get("kind")
    if version==1:
        if gate in {"static_interference","physical_mounting"} and kind=="part":return False,"Legacy single-part scope"
        if gate=="catalogue_parts" and scope.get("purchased")=="no":return False,"No purchased components"
        if gate in {"kinematics","dynamic_clearance"} and scope.get("motion")=="no":return False,"No mechanism"
        return True,"Legacy applicable gate"
    if gate=="catalogue_parts" and scope.get("purchased")=="no": return False,"No purchased or referenced catalogue components"
    if gate=="static_interference" and kind=="part" and scope.get("multi_body")=="no":return False,"Standalone single-body part; geometry must still be checked"
    if gate=="physical_mounting" and kind=="part" and scope.get("interfaces")=="no":return False,"Standalone part has no physical mating/mounting interfaces"
    if gate=="installation" and kind=="part" and scope.get("interfaces")=="no" and scope.get("purchased")=="no":return False,"No assembly or externally installed interfaces"
    if gate in {"kinematics","dynamic_clearance"} and scope.get("motion")=="no":return False,"No required relative mechanical motion"
    if gate=="engineering_performance" and scope.get("performance")=="no":return False,"Declared nonfunctional geometry-only exercise; safety screen still applies"
    # Drawings are still a future deliverable, not falsely N/A, unless scope genuinely excludes them.
    if gate=="drawings_bom" and scope.get("drawings")=="no" and scope.get("stage")!="manufacturing":return True,"Not requested at current stage; production drawing gate remains open"
    return True,"Applicable or pending scope clarification"

def required_now(gate, scope, version=2):
    applies,_=applicability(gate,scope,version)
    if not applies:return False
    if version==1:return True
    stage=scope.get("stage","engineering")
    if gate=="drawings_bom":return stage=="manufacturing" or scope.get("drawings")!="no"
    if stage=="cad":return gate in CAD_REQUIRED
    return True

def applicable(gate, scope):
    return applicability(gate,scope,2)[0]

def template(kind, motion, purchased, stage="engineering", interfaces="unknown", multi_body="unknown", performance="yes", drawings="no"):
    scope = dict(kind=kind,motion=motion,purchased=purchased,stage=stage,interfaces=interfaces,multi_body=multi_body,performance=performance,drawings=drawings)
    gates=[]
    for k,v in GATES.items():
        applies,why=applicability(k,scope)
        gates.append(dict(id=k,criterion=v,applicable=applies,applicability_reason=why,required_now=required_now(k,scope),status="NOT_RUN" if applies else "NOT_APPLICABLE",finding="" if applies else why,evidence=[],next_action=ACTIONS[k] if applies else "Confirm scope against actual model"))
    return {"schema_version": 2, "project": {"name": "", "revision": ""}, "scope": scope,
            "model": {"path": "", "sha256": ""}, "related_models": [], "gates":gates}

def nonempty(v):
    return isinstance(v,str) and bool(v.strip())

def check_file(item, root, tag, errors):
    if not isinstance(item,dict):
        errors.append(f"{tag}: expected file record object")
        return
    path, sha = item.get("path"), item.get("sha256")
    if not nonempty(path) or not isinstance(sha,str) or not re.fullmatch(r"[0-9a-fA-F]{64}",sha):
        errors.append(f"{tag}: missing relative path or SHA-256")
        return
    p = Path(path)
    if p.is_absolute():
        errors.append(f"{tag}: absolute path is not portable")
        return
    try:
        p = (root/p).resolve()
        p.relative_to(root)
        if not p.is_file():
            raise ValueError("not a file")
        if digest(p) != sha.lower():
            errors.append(f"{tag}: evidence changed (SHA-256 mismatch)")
    except (ValueError,OSError) as exc:
        errors.append(f"{tag}: unavailable or outside report folder ({exc})")

def validate(report, root):
    root = root.resolve()
    errors = []
    if not isinstance(report,dict):
        return ["Record must be an object"]
    version=report.get("schema_version")
    if version not in (1,2): errors.append("Unsupported schema version")
    project = report.get("project")
    if not isinstance(project,dict) or not all(nonempty(project.get(k)) for k in ("name","revision")):
        errors.append("Project name and revision required")
    scope=report.get("scope")
    if not isinstance(scope,dict) or scope.get("kind") not in {"part","assembly"} or any(scope.get(k) not in {"yes","no","unknown"} for k in ("motion","purchased")):
        errors.append("Invalid scope: specify part/assembly and yes/no/unknown for motion and purchased")
        scope={}
    if version==2:
        if scope.get("stage") not in STAGES or any(scope.get(k) not in {"yes","no","unknown"} for k in FLAGS):
            errors.append("Schema 2 scope requires stage and motion/purchased/interfaces/multi_body/performance/drawings flags")
        relevant=["motion","purchased","performance","drawings"]
        if scope.get("kind")=="part":relevant+=["interfaces","multi_body"]
        for k in relevant:
            if scope.get(k)=="unknown":errors.append(f"Unresolved scope classification: {k}")
        if scope.get("performance")=="no" and scope.get("stage")!="cad":
            errors.append("Nonfunctional performance exemption is only allowed for CAD-stage geometry exercises")
    elif scope.get("motion")=="unknown" or scope.get("purchased")=="unknown":
        errors.append("Scope applicability remains unknown")
    check_file(report.get("model"),root,"Model",errors)
    related=report.get("related_models",[])
    if not isinstance(related,list):
        errors.append("related_models must be a list of delivered export records");related=[]
    for i,m in enumerate(related):check_file(m,root,f"Related model {i+1}",errors)
    reviewed_hashes={m["sha256"].lower() for m in [report.get("model"),*related]
                     if isinstance(m,dict) and isinstance(m.get("sha256"),str)}
    gates = report.get("gates")
    if not isinstance(gates,list): return errors + ["gates must be a list"]
    seen=set()
    for g in gates:
        if not isinstance(g,dict):
            errors.append("Gate must be an object");continue
        k, st = g.get("id"),g.get("status")
        if not isinstance(k,str) or k not in GATES:
            errors.append(f"Unknown gate: {k}");continue
        if k in seen:
            errors.append(f"Duplicate gate: {k}");continue
        seen.add(k)
        if not isinstance(st,str) or st not in STATUSES:
            errors.append(f"{k}: invalid status {st}");continue
        applies,why=applicability(k,scope,version)
        now=required_now(k,scope,version)
        if version==2:
            if g.get("applicable") is not applies or g.get("required_now") is not now:
                errors.append(f"{k}: applicability/stage mismatch; regenerate plan after scope changes")
            if not nonempty(g.get("applicability_reason")) or not nonempty(g.get("next_action")):
                errors.append(f"{k}: applicability reason and next action required")
        if not nonempty(g.get("criterion")) or (st in {"PASS","FAIL","BLOCKED","NOT_APPLICABLE"} and not nonempty(g.get("finding"))):
            errors.append(f"{k}: criterion and actual finding required")
        if st=="NOT_APPLICABLE":
            if applies:
                errors.append(f"{k}: N/A not allowed for declared scope")
            continue
        if not applies:
            errors.append(f"{k}: excluded gate must be NOT_APPLICABLE");continue
        if st!="PASS":
            if now or st=="FAIL":errors.append(f"{k}: {st}")
            continue
        ev = g.get("evidence")
        if not isinstance(ev,list) or not ev:
            errors.append(f"{k}: PASS lacks evidence")
            continue
        for i,e in enumerate(ev):
            check_file(e,root,f"{k} evidence {i+1}",errors)
            # Known audit JSON marked PASS cannot contain failed/blocked geometry issues.
            # Other tool evidence requires engineering review; do not infer its semantics.
            if isinstance(e,dict) and isinstance(e.get("path"),str):
                try:
                    p=(root/e["path"]).resolve();p.relative_to(root)
                    if p.suffix.lower()==".json" and p.is_file():
                        a=json.loads(p.read_text())
                        if isinstance(a,dict) and a.get("audit_type") in {"mekrin-step-screen","mekrin-intent-check"}:
                            if not isinstance(a.get("source_sha256"),str) or a["source_sha256"].lower() not in reviewed_hashes:
                                errors.append(f"{k}: STEP audit is stale or belongs to an unlisted model/export")
                            if a.get("status") not in {"SCREEN_CLEAR","CHECK_CLEAR"} and k in {"geometry","static_interference","physical_mounting","tolerances"}:
                                errors.append(f"{k}: raw CAD audit is not clear ({a.get('status')}); retain raw result and resolve/review findings individually")
                            if version==2 and a.get("audit_type")=="mekrin-step-screen" and isinstance(report.get("model"),dict) and a.get("source_sha256")==report["model"].get("sha256"):
                                if a.get("kind") is not None and a.get("kind")!=scope.get("kind"):
                                    errors.append(f"{k}: actual audit hierarchy differs from scope")
                                if scope.get("kind")=="part" and scope.get("multi_body")=="no" and a.get("solid_count") is not None and a.get("solid_count")!=1:
                                    errors.append(f"{k}: actual audit shows a multi-body/empty part, contradicting scope")
                            if a.get("audit_type")=="mekrin-intent-check" and a.get("status")=="CHECK_CLEAR":
                                checks=a.get("checks")
                                if not isinstance(checks,list) or not checks or any(not isinstance(x,dict) or x.get("status")!="PASS" for x in checks):
                                    errors.append(f"{k}: clear intent report lacks passing measurements")
                                if not isinstance(a.get("spec_sha256"),str) or not re.fullmatch(r"[0-9a-fA-F]{64}",a["spec_sha256"]):
                                    errors.append(f"{k}: intent report lacks independently authored spec hash")
                            if k=="physical_mounting" and len(ev)==1:
                                errors.append(f"{k}: geometry audit alone cannot prove physical attachment; attach interface/mounting evidence")
                except (ValueError,OSError):
                    pass
    errors.extend(f"Missing gate: {k}" for k in GATES if k not in seen)
    return errors

def self_test():
    import copy
    with tempfile.TemporaryDirectory() as t:
        root=Path(t); f=root/"evidence.txt"; f.write_text("synthetic fixture, not real engineering evidence")
        ref={"path":f.name,"sha256":digest(f)}
        r=template("assembly","yes","yes",drawings="yes")
        assert validate(r,root), "incomplete report must hold"
        r["project"]={"name":"synthetic fixture","revision":"T1"}; r["model"]=ref
        for g in r["gates"]:
            if g["applicable"]:g.update(status="PASS",finding="synthetic test record",evidence=[ref])
        assert not validate(r,root)
        for bad in ("FAIL","BLOCKED","NOT_RUN","NOT_APPLICABLE"):
            q=copy.deepcopy(r);q["gates"][0]["status"]=bad
            assert validate(q,root),bad
        q=copy.deepcopy(r);q["gates"].pop();assert validate(q,root)
        q=copy.deepcopy(r);q["gates"].append(q["gates"][0]);assert validate(q,root)
        q=copy.deepcopy(r);q["gates"][0]["evidence"]=[];assert validate(q,root)
        q=copy.deepcopy(r);q["scope"]["motion"]="unknown";assert validate(q,root)
        q=copy.deepcopy(r);q["model"]["path"]="../outside";assert validate(q,root)
        q=copy.deepcopy(r);q["model"]["sha256"]="0"*64;assert validate(q,root)
        a=root/"audit.json";a.write_text(json.dumps({"audit_type":"mekrin-step-screen","status":"HOLD"}))
        q=copy.deepcopy(r);next(g for g in q["gates"] if g["id"]=="static_interference")["evidence"]=[{"path":a.name,"sha256":digest(a)}]
        assert validate(q,root)
        a.write_text(json.dumps({"audit_type":"mekrin-step-screen","status":"SCREEN_CLEAR","source_sha256":"0"*64}))
        q=copy.deepcopy(r);next(g for g in q["gates"] if g["id"]=="geometry")["evidence"]=[{"path":a.name,"sha256":digest(a)}]
        assert validate(q,root), "stale audit must hold"
        a.write_text(json.dumps({"audit_type":"mekrin-step-screen","status":"SCREEN_CLEAR","source_sha256":ref["sha256"]}))
        next(g for g in q["gates"] if g["id"]=="geometry")["evidence"]=[{"path":a.name,"sha256":digest(a)}]
        assert not validate(q,root), "matching synthetic test audit"
        single=template("part","no","no","cad","no","no","no","no")
        single["project"]={"name":"synthetic standalone geometry","revision":"T2"};single["model"]=ref
        for g in single["gates"]:
            if g["required_now"]:g.update(status="PASS",finding="synthetic fixture",evidence=[ref])
        assert not validate(single,root), validate(single,root)
        assert next(g for g in single["gates"] if g["id"]=="kinematics")["status"]=="NOT_APPLICABLE"
        assert next(g for g in single["gates"] if g["id"]=="drawings_bom")["status"]=="NOT_RUN"
        part=template("part","no","no","engineering","yes","yes","yes","no")
        assert next(g for g in part["gates"] if g["id"]=="physical_mounting")["applicable"]
        assert next(g for g in part["gates"] if g["id"]=="static_interference")["applicable"]
        q=copy.deepcopy(single);next(g for g in q["gates"] if g["id"]=="geometry")["status"]="NOT_APPLICABLE"
        assert validate(q,root)
        q=copy.deepcopy(single);q["scope"]["stage"]="manufacturing";assert validate(q,root)
        f.write_text("tampered");assert validate(r,root)
    print("Gate regression tests passed (synthetic records; no engineering certification).")
    return 0

def main():
    p=argparse.ArgumentParser(description=__doc__)
    cmd=p.add_subparsers(dest="cmd",required=True)
    t=cmd.add_parser("template");t.add_argument("--kind",choices=["part","assembly"],required=True)
    for k in FLAGS:
        default="yes" if k=="performance" else "no" if k=="drawings" else "unknown"
        t.add_argument("--"+k.replace("_","-"),choices=["yes","no","unknown"],default=default)
    t.add_argument("--stage",choices=STAGES,default="engineering")
    t.add_argument("--output",type=Path,required=True)
    c=cmd.add_parser("check");c.add_argument("report",type=Path)
    cmd.add_parser("self-test")
    a=p.parse_args()
    if a.cmd=="self-test":return self_test()
    if a.cmd=="template":
        if a.output.exists(): print("Refusing to overwrite existing review record",file=sys.stderr);return 2
        a.output.write_text(json.dumps(template(a.kind,a.motion,a.purchased,a.stage,a.interfaces,a.multi_body,a.performance,a.drawings),indent=2)+"\n")
        print("Adaptive plan generated; applicable checks are NOT_RUN until evidence is obtained. Review required_now and next_action.");return 0
    try:
        report=json.loads(a.report.read_text());errors=validate(report,a.report.resolve().parent)
    except (ValueError,OSError) as exc:
        print(f"HOLD: {exc}",file=sys.stderr);return 2
    if errors:
        print("HOLD — record incomplete, inconsistent or contains unresolved checks")
        for e in errors:print(" -",e)
        return 1
    future=[g["id"] for g in report["gates"] if g.get("status") in {"BLOCKED","NOT_RUN"}]
    stage=report.get("scope",{}).get("stage","legacy engineering")
    print(f"SCOPE RECORD COMPLETE ({stage}) — references/status consistency only; NOT certification.")
    if future:print("Remaining applicable gates outside completed scope: "+", ".join(future)+"; manufacturing readiness remains HOLD.")
    else:print("Qualified engineering review and applicable approval remain required.")
    return 0
if __name__=="__main__":
    sys.exit(main())
