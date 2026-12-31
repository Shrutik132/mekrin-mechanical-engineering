# MEKRIN Mechanical Engineering v3.0

**Latest release — v3.0 (2027-01-01).** All eight roadmap areas have a bounded
executable implementation in the consolidated release.

| Download | Purpose |
|---|---|
| [MEKRIN_Engineering_v3.zip](MEKRIN_Engineering_v3.zip) | Complete editable v3 source tree, requirements, examples, tests, demo STEP/PDF/DXF and reports |
| [MEKRIN_Claude_Skill_v3.zip](MEKRIN_Claude_Skill_v3.zip) | Claude/Agent Skills upload package |
| [MEKRIN_Mechanical_Engineering_Skill_v3.py](MEKRIN_Mechanical_Engineering_Skill_v3.py) | Self-contained offline installer with embedded plain-text v3 sources |
| [MEKRIN_V3_RELEASE.md](MEKRIN_V3_RELEASE.md) | Feature matrix, tested scope and limitations |

The v3 source is packaged as a versioned archive and embedded portable Python
installer. Extract it into a new directory, or run:

```bash
python MEKRIN_Mechanical_Engineering_Skill_v3.py --output MEKRIN-Engineering-v3 --claude-zip
python MEKRIN_Mechanical_Engineering_Skill_v3.py --self-test
python MEKRIN_Mechanical_Engineering_Skill_v3.py --self-test --with-cad
```

CAD mode requires the optional dependencies in the generated v3 directory.
The repository's original unversioned skill folder, requirements file,
standalone skill and v2 benchmark remain available as the historical v2 source.
The paired v2 Claude benchmark is [here](benchmarks/CLAUDE_LIVE_RESULTS.md).
The new local v3 regression suite passed all 18 tests, plus v2 regressions;
a new live comparison against AI providers has not been performed.
No full native CAD/CAE solver, complete verified supplier database, certified
engineering or manufacturing approval, or general model superiority is claimed.

No licence has been assigned.

---

## Previous v2 release documentation

## V2 capabilities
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

The bundled regression tests cover clean/colliding/floating assembly fixtures, wrong occurrence count, correct/wrong cylinder size and placement, point probes, unit mistakes, adaptive scope, and stale/tampered evidence. CI is prepared to run on GitHub, but a successful GitHub CI run is not asserted until observed. The tests do not prove that all AI-generated designs are feasible, or that Claude Opus/Sonnet, Gemini or ChatGPT will generate equal results. No benchmark against a vendor's latest model is claimed. Independent engineering review and applicable standards, testing and approvals remain necessary for real manufactured products, especially safety-critical systems.

This repository contains only the reusable workflow, code and synthetic test logic; no private customer models, CAD files, account IDs, tokens or personal source data. Review all sources before publication. Select an appropriate public licence before permitting reuse; no licence is assigned by default.
