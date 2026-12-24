#!/usr/bin/env python3
"""Local execution capability probe, no installs, networking or private file scans."""
import argparse, importlib.util, json, platform, shutil, sys, tempfile
from pathlib import Path

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cad",action="store_true",help="Actually import kernel and perform a synthetic STEP write/read test")
    p.add_argument("--output",type=Path)
    a=p.parse_args()
    if a.output and a.output.exists():p.error("fresh output path required")
    r={"python":sys.version.split()[0],"platform":platform.system(),
       "module_discovery":{},"command_discovery":{},"cad_probe":{"status":"NOT_RUN"},
       "limitations":["Discovery is not proof of usability; no commercial CAD connectors or provider-specific tools probed","Synthetic STEP probe is not an engineering validation"]}
    for m in ("build123d","OCP","cadquery","FreeCAD","reportlab","ezdxf","numpy","scipy"):
        try:r["module_discovery"][m]=bool(importlib.util.find_spec(m))
        except (ImportError,ValueError):r["module_discovery"][m]=False
    for cmd in ("FreeCAD","FreeCADCmd","openscad","gmsh","ccx"):
        r["command_discovery"][cmd]=bool(shutil.which(cmd))
    if a.cad:
        try:
            import build123d as b
            s=b.Solid.make_box(20,10,8)-b.Solid.make_cylinder(2,8,b.Plane(origin=(10,5,0)))
            with tempfile.TemporaryDirectory() as tmp:
                f=Path(tmp)/"synthetic.step";b.export_step(s,f);q=b.import_step(str(f));solids=q.solids()
                if len(solids)!=1 or not solids[0].is_valid or abs(solids[0].volume-s.volume)>1e-4:raise RuntimeError("STEP readback mismatch")
                r["cad_probe"]={"status":"PROBE_OK","kernel":getattr(b,"__version__","unknown"),"solid_count":len(solids),"readback_volume_mm3":float(solids[0].volume)}
        except Exception as e:r["cad_probe"]={"status":"BLOCKED","reason":str(e)}
    answer=json.dumps(r,indent=2)
    if a.output:a.output.write_text(answer+"\n")
    print(answer)
    return 2 if r["cad_probe"]["status"]=="BLOCKED" else 0
if __name__=="__main__":sys.exit(main())
