#!/usr/bin/env python3
"""Synthetic geometry regression tests; optional build123d required."""
import json, subprocess, sys, tempfile
from pathlib import Path
import build123d as b
def main():
    audit=Path(__file__).with_name("audit_step.py")
    with tempfile.TemporaryDirectory() as t:
        root=Path(t)
        def model(name,coords):
            children=[]
            for i,x in enumerate(coords):
                s=b.Solid.make_box(10,10,10,b.Plane(origin=(x,0,0)))
                s.label=f"block_{i}";children.append(s)
            group=b.Compound(children=children);group.label=name
            p=root/(name+".step");b.export_step(group,p);return p
        clean=model("clean",[0,10]);bad=model("bad",[0,9,40])
        def run(path,count,name):
            dest=root/(name+".json")
            proc=subprocess.run([sys.executable,str(audit),str(path),"--kind","assembly","--expected-occurrences",str(count),"--root-index","0","--output",str(dest)],capture_output=True,text=True)
            if not dest.exists():raise RuntimeError(proc.stderr)
            return proc.returncode,json.loads(dest.read_text())
        code,c=run(clean,2,"clean_result");assert code==0 and c["status"]=="SCREEN_CLEAR"
        code,d=run(bad,3,"bad_result");assert code==1 and len(d["overlaps"])==1 and len(d["disconnected_groups"])==1
        code,w=run(bad,2,"count_result");assert code==2 and w["status"]=="BLOCKED"
        print("STEP regressions passed: clean assembly, collision + floating part, wrong occurrence count.")
if __name__=="__main__":main()
