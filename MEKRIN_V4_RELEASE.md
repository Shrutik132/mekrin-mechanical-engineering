# MEKRIN v4.0.0 — 2027-01-01

## New executable capability

- Advanced B-rep recipes: polygon/profile extrusion, loft, revolve, sweep, fillet, chamfer, one exact L bend and sampled involute gear; STEP round-trip and independent nominal intent checking.
- Explicit datum-aligned fixed, revolute and sliding placement, linear joint coupling, analytic cylinder/point evidence, readback, exact B-rep collision and requested gap/closure checks.
- Small linear tetrahedral 3D elastic, thermal and modal solvers; external mesh input and axis-aligned rectangular solid meshing, residual/reaction and stress/flux result output. Not general automatic meshing.
- Typed project task DAG with role assignment, fail-closed dependencies, input/output hashes, revision reports and local reusable integrity-checked history. No vendor AI APIs are invoked.
- Assembled and exploded A3 PDF/DXF review drawing, occurrence schedule and limited balloons, prior v3 dimensioned one-solid drawing and counted BOM.
- Actual measured geometry process windows, evidence-checked catalogue consolidation, and weighted mass/material cost trade study for supplied cantilever candidates.
- V2/V3 regression checks retained. No use of local LLMs or SolidWorks required for supported recipes.

## Validation performed locally

Python 3.12 / build123d 0.10.0 / SciPy 1.17.0 / numpy 2.3.5. 18 v4 regression tests (4 non-native, 14 CAD/numerical) passed; covers positive intent, bad/wrong datum, collision, joint limit, coupling, independent stress and heat-flux patches, axial tension at two mesh sizes, modal eigenvalues, singular case rejection, invalid dependency, stale artifacts, catalogue proxy refusal, and process limits. Synthetic end-to-end demo includes two solid parts, one assembly, individual part PDF/DXF, exploded assembly PDF/DXF, BOM CSV, 3D elasticity solution and report. Test does not prove industrial design correctness or real-world load capacity.

## Usage

Extract full archive, run the command examples in README and references/engineering-engine-v4.md. Claude or supported Agent Skills host can upload the skill ZIP; for text-only hosts copy standalone/SKILL.md. The portable Python generator builds a fresh source repository (never overwrites existing directory); run --help or --self-test --with-cad after installing required libraries.

## Remaining limitations

No arbitrary general CAD geometry guarantee, universal nonlinear mechanical mate solver, commercial-level drawing or CAM engine, complete NZ supplier library, geometric mesher for arbitrary B-reps, nonlinear/contact CFD or structural certification. Gear and bend recipes have documented restrictions. No claim of superiority to any AI model. Catalogue source bytes must be verified and actual rating/market availability independently confirmed. All outputs NOT_AUTHORIZED for production; final adaptive gate and qualified engineering signoff remain required.

No licence has been assigned to this project. Prior versions remain available. Source includes synthetic fixtures and the small existing documented starter catalogue only.
