# MEKRIN v3.0 - consolidated engineering engine

All proposed roadmap areas V3–V10 have a first executable implementation
in one release. This is deliberately a bounded, engineer-reviewed design
framework, not a replacement for a commercial CAD/CAE suite.

| Area | Implemented in this release | Outstanding |
|---|---|---|
| Knowledge | Deterministic dimensional tolerance, beam, pin, buckling, hydraulic, material/source checks | Comprehensive engineering standards and material database, validated load cases |
| Catalogue | Starter SKF and Trailparts records with source notes and checksums; dimension-range search | Full OEM CAD, actual NZ stock, exact installation geometry/rating verification |
| Assembly | Actual STEP occurrence identity, grounding tree, geometric anchor proximity, all-pair static/pose solid checks | Actual fastener, restraint, mating feature and installation proof |
| Kinematics | Fixed, revolute, prismatic tree forward kinematics, sampled Cartesian grid, restricted conservative single-axis separation bound | General closed-loop mate solver, synchronized drive constraints, continuous multi-axis proof |
| Manufacturing | User/evidence-sourced process limits for six methods; worst-case tolerance fits and stacks | Actual tooling/setup/cutting/weld/bend/inspection analysis, qualified release |
| Drawings | Reopened model's three orthographic HLR views, arrowheads and centered dimensions, functional schedule, A3 PDF/DXF; counted assembly BOM | Complete manufacturing GD&T, balloons, native/custom titleblock template import, part/assembly release |
| Simulation | Linear 1D beam FEM, mesh comparison, analytical and reaction balance | Actual 3D nonlinear, thermal, vibration, contact and fatigue solvers |
| Self-correction | Bounded smallest-area rectangular beam sizing, regeneration and readback; frozen intent checks for declarative CAD features | Arbitrary automatic repair/optimization and provider model training |

Existing v2 verification scripts and adaptive release gates remain. The
numerical engine is dependency-free. Optional native CAD needs Python
and the declared dependencies. Read the v3 reference for schemas.

Validation on Python 3.12: 18 new regression tests passed (numerical,
catalogue, B-rep, motion, drawing, sizing); original v2 gate, STEP audit
and intent regression suites passed. Synthetic fixtures are not manufacturing
or safety approvals. A new live controlled pairwise AI provider benchmark has
not been performed. No superiority over any frontier model is claimed.

Public repository visibility and absence of an assigned licence are unchanged.
