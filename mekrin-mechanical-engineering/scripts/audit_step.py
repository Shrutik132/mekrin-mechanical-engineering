#!/usr/bin/env python3
"""Exact B-rep STEP geometry screening (build123d 0.10.0). Does not prove attachment or continuous travel."""
import argparse
import hashlib
import itertools
import json
import math
import sys
from pathlib import Path

def digest(p):
    h=hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda:f.read(1024*1024),b""):h.update(chunk)
    return h.hexdigest()

def gap(a,b):
    return math.sqrt(sum(max(a[0][i]-b[1][i],b[0][i]-a[1][i],0)**2 for i in range(3)))

def candidate_pairs(boxes,threshold):
    """Sweep expanded X ranges, then exact Euclidean AABB distance; no near pair dropped."""
    order=sorted(range(len(boxes)),key=lambda i:(boxes[i][0][0],i))
    active=[]
    for i in order:
        lo=boxes[i][0][0]
        active=[j for j in active if boxes[j][1][0]+threshold>=lo]
        for j in active:
            if gap(boxes[i],boxes[j])<=threshold:yield min(i,j),max(i,j)
        active.append(i)

def broad(a,b):
    return all(min(a[1][i],b[1][i])-max(a[0][i],b[0][i])>1e-8 for i in range(3))

def bbox(s):
    q=s.bounding_box();return tuple(q.min),tuple(q.max)

def components(count,edges):
    g=[set() for _ in range(count)]
    for a,b,_ in edges:g[a].add(b);g[b].add(a)
    remaining=set(range(count));out=[]
    while remaining:
        i=min(remaining);remaining.remove(i);todo=[i];group=[i]
        while todo:
            for j in g[todo.pop()] & remaining:
                remaining.remove(j);todo.append(j);group.append(j)
        out.append(sorted(group))
    return sorted(out,key=lambda group:(-len(group),group))

def audit(a):
    report={"audit_type":"mekrin-step-screen","schema_version":1,"source":a.step.name,
            "source_sha256":digest(a.step),"kind":a.kind,"expected_occurrences":a.expected_occurrences,
            "volume_threshold_mm3":a.overlap_mm3,"proximity_threshold_mm":a.contact_mm,
            "unit_basis":"build123d STEP import in mm; independently verify known dimensions and occurrence hierarchy",
            "limitations":["Static single pose only","Proximity is not physical restraint or fastening proof","No tolerances, assembly path, load or dynamic proof","Nominal overlap exceptions need documented pair-by-pair review; none auto-approved","Reported pair volume sums constituent solid intersections; internal overlaps may cause double counting"],
            "errors":[],"overlaps":[],"internal_overlaps":[],"proximity_groups":[],"disconnected_groups":[]}
    try:
        import build123d as b
    except ImportError as e:
        report["errors"].append("CAD runtime unavailable: "+str(e))
        report["status"]="BLOCKED";return report
    report["kernel_version"]=getattr(b,"__version__","unknown")
    def volume(s,t):
        q=s.intersect(t)
        if q is None:return 0.
        if isinstance(q,b.Shape):return sum(float(w.volume) for w in q.solids())
        return sum(float(w.volume) for p in q for w in p.solids())
    try:
        sh=b.import_step(str(a.step))
        children=list(sh.children)
        if a.kind=="assembly":
            groups=children
            if len(groups)!=a.expected_occurrences:
                raise ValueError(f"Top-level occurrence count {len(groups)} != authoritative expected {a.expected_occurrences}; recover proper assembly export, do not treat bodies as occurrences")
            if not a.root_index or any(i<0 or i>=len(groups) for i in a.root_index):
                raise ValueError("Specify actual grounded root(s), using --root-index and 0-based occurrence index")
        else:
            if a.expected_occurrences!=1:raise ValueError("Part mode expects exactly one part")
            groups=[sh]
        n=len(groups)
        report["actual_occurrences"]=n
        report["envelope_mm"]=list(sh.bounding_box().size)
        if a.expected_envelope_mm is not None:
            if any(abs(v-t)>a.envelope_tolerance_mm for v,t in zip(report["envelope_mm"],a.expected_envelope_mm)):
                report["errors"].append("Expected envelope mismatch")
        # No geometry hierarchy assumptions for any nested subcomponents: explicitly inspect top-level grouping.
        boxes=[bbox(s) for s in groups]
        ss=[];names=[]
        for i,s in enumerate(groups):
            ident=f"{i:04d}:{s.label or 'unnamed'}";names.append(ident)
            solids=list(s.solids())
            if not solids:report["errors"].append(f"{ident}: no solids")
            invalid=0;nonpositive=0
            for t in solids:
                valid=t.is_valid
                if callable(valid):valid=valid()
                if not valid:invalid+=1
                if not math.isfinite(float(t.volume)) or t.volume<=0:nonpositive+=1
            if invalid or nonpositive:report["errors"].append(f"{ident}: {invalid} invalid, {nonpositive} nonpositive solids")
            ss.append([(s,bbox(s)) for s in solids])
        report["occurrences"]=[{"index":i,"id":name,"solid_count":len(ss[i])} for i,name in enumerate(names)]
        report["solid_count"]=sum(len(g) for g in ss)
        expected_solids=a.expected_solids if a.expected_solids is not None else 1 if a.kind=="part" else None
        report["expected_solids"]=expected_solids
        if expected_solids is not None and report["solid_count"]!=expected_solids:
            report["errors"].append(f"Solid count {report['solid_count']} != expected {expected_solids}")
        report["all_distinct_occurrence_pairs"]=n*(n-1)//2
        exact_tests=0;internal_tests=0;edges=[];distance_tests=0
        for i,solids in enumerate(ss):
            for (j,(s,sb)),(k,(t,tb)) in itertools.combinations(enumerate(solids),2):
                if not broad(sb,tb):continue
                internal_tests+=1
                try:
                    v=volume(s,t)
                    if not math.isfinite(v):raise ArithmeticError("nonfinite volume")
                    if v>a.overlap_mm3:report["internal_overlaps"].append({"occurrence":names[i],"solid_indices":[j,k],"overlap_mm3":v})
                except Exception as e:report["errors"].append(f"Internal intersection {names[i]} solid {j}/{k}: {e}")
        broad_candidates=list(candidate_pairs(boxes,a.contact_mm))
        report["broad_phase_candidate_pairs"]=len(broad_candidates)
        report["provably_distant_pairs"]=report["all_distinct_occurrence_pairs"]-len(broad_candidates)
        for i,j in sorted(broad_candidates):
            # Sweep-and-prune is conservative: exact checks for every candidate, including fixed-fixed.
            v=0.;complete=True
            if broad(boxes[i],boxes[j]):
                for s,sb in ss[i]:
                    for t,tb in ss[j]:
                        if not broad(sb,tb):continue
                        exact_tests+=1
                        try:
                            w=volume(s,t)
                            if not math.isfinite(w):raise ArithmeticError("nonfinite volume")
                            v+=w
                        except Exception as e:
                            complete=False
                            report["errors"].append(f"Intersection {names[i]} / {names[j]}: {e}")
            if v>a.overlap_mm3:report["overlaps"].append({"pair":[names[i],names[j]],"overlap_mm3":v,"complete":complete})
            try:
                distance_tests+=1
                d=0. if v>a.overlap_mm3 else float(groups[i].distance_to(groups[j]))
                if not math.isfinite(d) or d<0:raise ArithmeticError("invalid distance")
                if d<=a.contact_mm:edges.append((i,j,d))
            except Exception as e:report["errors"].append(f"Distance {names[i]} / {names[j]}: {e}")
        report.update(exact_solid_pair_tests=exact_tests,internal_exact_tests=internal_tests,exact_distance_tests=distance_tests)
        if a.kind=="assembly":
            groups0=components(n,edges);roots=set(a.root_index)
            report["grounded_root_indices"]=sorted(roots)
            report["proximity_groups"]=[[names[i] for i in g] for g in groups0]
            report["disconnected_groups"]=[[names[i] for i in g] for g in groups0 if not roots.intersection(g)]
        report["status"]="HOLD" if any(report[k] for k in ("errors","overlaps","internal_overlaps","disconnected_groups")) else "SCREEN_CLEAR"
    except Exception as e:
        report["errors"].append(str(e))
        report["status"]="BLOCKED"
    return report

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("step",type=Path);p.add_argument("--kind",required=True,choices=["part","assembly"])
    p.add_argument("--expected-occurrences",required=True,type=int)
    p.add_argument("--expected-solids",type=int,help="Expected total solid bodies; defaults to 1 in part mode")
    p.add_argument("--root-index",type=int,action="append",help="0-based grounded occurrence; repeat for declared external supports")
    p.add_argument("--overlap-mm3",type=float,default=0.00001,help="Report volume greater than threshold, choose to suit kernel/units")
    p.add_argument("--contact-mm",type=float,default=0.5,help="Near-contact screening only; not a mounting tolerance")
    p.add_argument("--expected-envelope-mm",type=float,nargs=3,metavar=("X","Y","Z"))
    p.add_argument("--envelope-tolerance-mm",type=float,default=0.05)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    vals=[a.overlap_mm3,a.contact_mm,a.envelope_tolerance_mm]
    if a.expected_occurrences<1 or (a.expected_solids is not None and a.expected_solids<1) or any(not math.isfinite(x) or x<0 for x in vals):
        p.error("positive occurrence count and finite nonnegative thresholds required")
    if not a.step.is_file() or a.output.resolve()==a.step.resolve():p.error("input STEP must exist; output must not overwrite input")
    if a.kind=="assembly" and a.expected_occurrences<2:p.error("assembly must contain two or more occurrences")
    if a.output.exists():p.error("output already exists; preserve prior revision evidence")
    r=audit(a);a.output.write_text(json.dumps(r,indent=2)+"\n")
    print(f"{r['status']}: occurrences={r.get('actual_occurrences','unknown')}, pair overlaps={len(r['overlaps'])}, internal overlaps={len(r['internal_overlaps'])}, disconnected groups={len(r['disconnected_groups'])}, errors={len(r['errors'])}")
    print("This is static geometry screening, not a physical mounting or manufacturing release.")
    return 0 if r["status"]=="SCREEN_CLEAR" else 1 if r["status"]=="HOLD" else 2
if __name__=="__main__":
    sys.exit(main())
