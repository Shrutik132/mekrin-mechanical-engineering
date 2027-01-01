# MEKRIN Mechanical Engineering — v4.0

**AI-independent, evidence-first mechanical CAD development kit.** Latest development release: v4.0.0. V4 retains the prior evidence checks and adds advanced B-rep features, datum-constrained assembly placement, linear 3D tetrahedral elastic/thermal/modal solvers, assembly/exploded review drawings, measured manufacturing limits, catalogue merging, weighted candidate studies and a dependency-aware workflow with verified report history. These are bounded tools; not all industrial CAD/CAE functionality or manufacturing authorization.

- [V4 full source archive](MEKRIN_Engineering_v4.zip) (GitHub release repository)
- [Claude / Agent Skills ZIP](MEKRIN_Claude_Skill_v4.zip)
- [Portable Python source installer](MEKRIN_Mechanical_Engineering_Skill_v4.py)

Extract the full archive to access the complete v4 source, executable scripts and tests. In the release repository the unversioned historical files may remain for compatibility; use the v4 archive/installer rather than the older root skill. In the extracted source see `mekrin-mechanical-engineering/references/engineering-engine-v4.md`.

## Quick start (Windows PowerShell)

```powershell
py -3.12 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements-cad.txt
.venv\Scripts\python.exe mekrin-mechanical-engineering/scripts/project_engine.py demo --out demo-v4-new
.venv\Scripts\python.exe mekrin-mechanical-engineering/scripts/test_engine_v4.py --cad
```

If Python 3.12 launcher is unavailable, install Python 3.12 or use an existing verified compatible Python executable. No SolidWorks or local LLM is needed for supported deterministic recipes. For natural-language work, upload the skill ZIP to your AI's compatible skill interface or provide its folder and instructions; actual CAD/FEA needs the runtime. Use the resulting STEP/PDF/DXF/BOM and reports, not a claim alone. If the AI cannot execute CAD, generate exact inputs and execute locally.

**Prompt:** "Use MEKRIN v4. Freeze requirements and independent intent, design the parts and assembly with verified interfaces, execute the applicable CAD, numerical, process, motion and release checks, generate STEP, PDF/DXF and BOM. Show blocked gates and arrange revisions; do not claim manufacturing approval."

## Compatibility and previous workflow


The earlier v2/v3 workflow remains supported. MEKRIN calls a CAD kernel and now includes a bounded FE solver; it is not a trained model, comprehensive supplier database or certification authority.

## Prior v3 consolidated roadmap

V3.0 adds executable knowledge checks, source-checked component/material records, deterministic recipe CAD, worst-case tolerance stacks, tree kinematics and sampled nominal clearance with limited continuous separation bounds, process-rule screening, PDF/DXF review drawings, counted assembly BOM, limited 1D beam finite elements, and bounded automatic rectangular sizing/rebuild/readback. See [the v3 executable reference](mekrin-mechanical-engineering/references/engineering-engine-v3.md), [examples](mekrin-mechanical-engineering/examples) and regression suite.

V3 implemented a bounded first capability in each roadmap area, not a complete commercial CAD/CAE system. It includes a small, source-linked starter catalogue but not a comprehensive verified supplier library, a universal closed-loop mate solver, arbitrary-geometry 3D FEA, complete manufacturing drawings or unlimited automatic design repair. Actual source evidence, current engineering standards and specialist tools remain required. Use the exact output and gate statuses. No comparative accuracy increase is asserted without new paired live testing.

```bash
python mekrin-mechanical-engineering/scripts/test_engine_v3.py
python mekrin-mechanical-engineering/scripts/test_engine_v3.py --cad
```

## What's retained from v2
- Adaptive part/assembly/interface/motion/drawing and stage applicability: exclude only irrelevant tests. Plan concrete next actions, execute applicable checks, repair source and rerun.
- Claude 3D Builds/native CAD capability routing, local B-rep and live CAD integration, text-only fallback with honest blockers.
- Independent functional intent checking from reopened STEP: bounding dimensions, absolute datum limits, body count, volume, analytic cylinder diameter/axis/span and material/void point probes.
- Conservative sweep-and-prune broad phase for all-pair interference candidates, exact kernel intersections, internal-body overlaps, and disconnected proximity groups. Contact does not prove fastening.
- Evidence check with revision hashes, scope consistency, stale model/intent checks and stage-specific completion. A record or a clean geometry screen is not a manufacturing release.
- Local capability doctor and reproducible regression fixtures. Evidence remains required for materials, catalogue parts, tolerance fits, loads, safety, process and physical installation.

## Install and use

**Claude app (Skills enabled):** Package the folder mekrin-mechanical-engineering/ as a ZIP with that directory at its root, then upload it through the Skills interface. Ask Claude to use MEKRIN and, when available, to use 3D Builds for an editable design, revision and STEP export. Claude 3D Builds beta offers STEP, STL and 3MF exports and preliminary stress estimates; feature/tool and plan availability vary. A native estimate is not a validated simulation. See https://claude.com/changelog/design-3d-parts-in-claude and https://support.claude.com/en/articles/12512198-how-to-create-custom-skills.

**Claude Code:** Copy the full skill directory into .claude/skills/ in a project or ~/.claude/skills/ for your user, then ask Claude to apply the skill. It can use an installed kernel and actual shell when permitted. See https://code.claude.com/docs/en/skills.

**Gemini:** In Customize > Skills > Create > Upload, import standalone/SKILL.md for text-only skill guidance or the full skill directory for scripts and references. Gemini CLI can link the local folder. Exact geometry needs a compatible installed runtime or actual native CAD tools. See https://support.google.com/gemini/answer/17094296 and https://geminicli.com/docs/cli/using-agent-skills/.

**ChatGPT, Codex and other Agent Skills hosts:** Import or discover the full skill folder through the supported interface. If only Markdown upload is supported, use standalone/SKILL.md. Other assistants can read the skill and references directly. Use local Python execution when the AI sandbox lacks CAD dependencies.

## Command-line examples

Python 3.10+ for gate logic, Python 3.12 with build123d==0.10.0 was used for native geometry regression in this release. Create a virtual environment and install requirements-cad.txt only if permitted/needed. Other documented CAD runtimes can be used via equivalent actual checks.

    python mekrin-mechanical-engineering/scripts/engineering_gate.py self-test
    python -m pip install -r requirements-cad.txt
    python mekrin-mechanical-engineering/scripts/doctor.py --cad
    python mekrin-mechanical-engineering/scripts/test_audit.py
    python mekrin-mechanical-engineering/scripts/test_intent.py

Example for one part with external interfaces but no moving or purchased parts:

    python mekrin-mechanical-engineering/scripts/engineering_gate.py template --kind part --motion no --purchased no --interfaces yes --multi-body no --performance yes --drawings no --stage engineering --output review.json

Adapt flags to actual requirements. Complete the actual evidence record, then run:

    python mekrin-mechanical-engineering/scripts/engineering_gate.py check review.json

Audit an assembly with a known count and grounded occurrence (replace illustrative 121 and 0):

    python mekrin-mechanical-engineering/scripts/audit_step.py model.step --kind assembly --expected-occurrences 121 --root-index 0 --output audit.json
    python mekrin-mechanical-engineering/scripts/intent_check.py model.step --spec intent.json --output intent-result.json

See references/cad-execution.md for the intent format. For a single part use --kind part --expected-occurrences 1; one solid is expected unless an actual multi-body count is specified. Do not flatten away occurrence identity. Define nominal feature targets before building; never retrofit acceptance criteria to the result. Actual N/A and postponed engineering requirements are distinct. Record HOLD or BLOCKED when execution, required inputs or verification are missing. For CAD-only work, report completed CAD scope separately from unresolved engineering/manufacturing gates.

## Verification and limits

The bundled regression tests also cover clean/colliding/floating assembly fixtures, wrong occurrence count, correct/wrong cylinder size and placement, point probes, unit mistakes, adaptive scope, and stale/tampered evidence. CI is prepared to run on GitHub, but a successful GitHub CI run is not asserted until observed. The tests do not prove that all AI-generated designs are feasible, or that Claude Opus/Sonnet, Gemini or ChatGPT will generate equal results. No benchmark against a vendor's latest model is claimed. Independent engineering review and applicable standards, testing and approvals remain necessary for real manufactured products, especially safety-critical systems.

This repository contains only the reusable workflow, code and synthetic test logic; no private customer models, CAD files, account IDs, tokens or personal source data. Review all sources before publication. Select an appropriate public licence before permitting reuse; no licence is assigned by default.
