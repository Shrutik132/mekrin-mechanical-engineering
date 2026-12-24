# CAD execution and accuracy
Read this reference when generating, revising, inspecting, assembling or exporting a model. No specific provider or CAD application is a required dependency.

## 1. Choose the best available execution route

Discover capabilities before committing to an implementation; use actual documented tools and their output. Do not assume tools are accessible merely because they exist commercially.

- **Native provider CAD artifact, including Claude 3D Builds:** When available, request an editable 3D Builds design and use its model/refinement tools. Create parametric parts and explicit assemblies where supported, inspect front/top/side/section/exploded views as relevant, obtain downloadable STEP and available source/native artifact. Ask for actual measured dimensions, physical connection details, motion configurations and relevant stress estimates. Do not invent an internal API, claim a native mate solver exists without proof or treat visual simulation as validated motion/FEA. Reopen exported STEP using a verified kernel or independent inspection; if unavailable, classify those checks as BLOCKED, not PASS. Claude 3D Builds was introduced in beta December 21, 2026, with STEP/STL/3MF export and preliminary stress estimates; actual access depends on plan and product environment. Official reference: https://claude.com/changelog/design-3d-parts-in-claude
- **Local shell/kernel (Claude Code, Gemini CLI, Codex, MEKRIN):** Probe Python and the actual geometry dependency. Run python scripts/doctor.py --cad if supplied. A successful synthetic readback establishes execution capability only. Prefer reproducible B-rep CAD source (build123d 0.10.0 tested, or another installed suitable tool). Never substitute an STL/mesh for an exact solid when STEP or CAD editing is requested. Use only APIs documented for installed versions. Do not install dependencies or send confidential CAD to third parties without authorization.
- **Live CAD connector or MCP server:** Inspect exposed capabilities and current project state; use feature creation, sketches, constraints, measurements, assembly/motion and exports only where actually supported. Prefer native history and catalogues if available. Do not execute undocumented operations or overwrite original files. Reopen the result and preserve revision. Autodesk Fusion in Claude requires a local Fusion session and MCP setup; it is optional, not an independent-engine requirement. Official reference: https://claude.com/marketplace/plugins/autodesk-fusion
- **Text-only / restricted runtime:** Use the same engineering plan, sources, parametric source/job and preliminary calculations if useful. State exact missing runtime or tool. Do not invent exported files, intersection measurements, simulation or geometry. Return reproducible source and instructions rather than pretending the cloud session performed CAD.

Agent Skills are portable instructions/resources, not a new CAD kernel. The skill must not hard-code a model name or require a provider-specific extension. When supported, use the current model's native visual reasoning to catch malformed features, then verify numerically. Visual inspection is additional evidence, not a replacement for dimensional/solid checking.

## 2. Author a measurable design before geometry

Build a short design manifest from the user's requirements, supplier drawings and calculations:
- Coordinate convention in mm, datum origin and axes, part IDs, hierarchy, quantity, material/process, feature IDs, design dimensions/tolerances and input provenance.
- Parameter table with named values, constraints and units. Do not independently duplicate a mating dimension; derive both parts from the shared interface.
- Use correct feature topology (e.g. bore/shaft, bolt pattern, extruded hollow section, bend line/flange, sheet thickness, real fastener seat) instead of superficially similar primitives.
- Define intended solid count and identity, mass/volume range where known, functional dimensions, hole axis/diameter, material/void points, allowable envelopes and mating clearances before generating geometry. Do not measure generated CAD and invent matching expectations afterwards.
- Define each grounded component, orientation/transform, attachment and motion relation. Maintain separate part definitions and occurrences; distinguish purchased OEM geometry, a dimensionally verified simplification, and unverified placeholders.
- Implement a small reproducible part builder for each feature family. Use ordered main features, holes and patterns, fillets/chamfers late, avoid geometric degeneracy. Validate each part before combining it. Preserve feature/parameter source.
- For sheet metal or stock fabrication, use sheet/section thickness, real profiles and cutting/bending data from actual process. For machined bores, provide meaningful datum and tolerance, not merely a visible cylinder.

## 3. Measure against intent on actual reopened geometry

Use python scripts/intent_check.py model.step --spec intent.json --output intent-result.json if supplied and the CAD dependency works. This checks specified dimensions and analytic cylindrical feature geometry, not every possible functional feature.

Use an independently authored JSON spec with schema_version 1, units mm, kind part or assembly, expected_occurrences, and checks with unique ID/type. Occurrence indices correspond to actual exported hierarchy (0 for a single part). Verify datum orientation and expected count before running. Supported check types:
- extent/min/max: axis x/y/z, value, tolerance (mm).
- volume: value/tolerance (mm3); solid_count: value/tolerance, normally 0.
- cylinder: diameter_mm, axis_point [x,y,z], axis_direction vector, diameter_tolerance_mm, position_tolerance_mm, angle_tolerance_deg, min_span_mm. Checks an analytic surface, not whether it is a fully through hole. Position is point-to-axis distance; specify sufficient independent features and datum measurements.
- probe: point [x,y,z], expect material or void, optional boundary_guard_mm. Samples are not full clearance proof; choose interior points away from boundaries, use multiple sections and additional geometry queries as needed.

Example spec for an illustrative 50 x 30 x 8 part with a Ø6 through hole at (12,10), axis +Z:

    {
      "schema_version": 1, "units": "mm", "kind": "part", "expected_occurrences": 1,
      "checks": [
        {"id":"width", "type":"extent", "axis":"x", "value":50, "tolerance":0.05},
        {"id":"thickness", "type":"extent", "axis":"z", "value":8, "tolerance":0.05},
        {"id":"hole-axis", "type":"cylinder", "diameter_mm":6, "axis_point":[12,10,0],
         "axis_direction":[0,0,1], "diameter_tolerance_mm":0.05,
         "position_tolerance_mm":0.05, "angle_tolerance_deg":0.1, "min_span_mm":7.9},
        {"id":"hole-void", "type":"probe", "point":[12,10,4], "expect":"void"},
        {"id":"wall-material", "type":"probe", "point":[2,10,4], "expect":"material"}
      ]
    }

These are illustrative tolerances, not universal manufacturing defaults. Include the independently sourced spec, measured output and hashes with review. Exact analytic planes/cylinders can be verified with the kernel; complex profiles, freeform dimensions, position tolerance, wall thickness and mates may require additional geometry queries and explicit design checks. Inspect cross-sections, hidden components, tool paths and functional features; visual snapshots alone do not prove precision.

## 4. Repair loop and performance

If a check fails, isolate the offending occurrence/feature and classify root cause (wrong unit, reference/datum, geometry, missing supplier interface, collision, insufficient clearance, fit, mounting, topology or export). Correct source parameters or feature/mate structure; never delete a part to hide a collision, move an unrelated part into space, enlarge a tolerance without engineering justification or change acceptance criteria after seeing results. Regenerate dependent items, validate feature checks and audit affected poses, then run whole-assembly regressions. Recompute hashes and explicitly document model changes.

Use a bounded repair loop (normally up to 3 meaningful iterations per distinct issue, more only if user permits and useful). Stop on unresolved critical unknowns, missing capability, lack of progress or safety issues; communicate specific blocker and next action. Do not repeatedly invoke an unavailable tool. Don’t spend runtime on inapplicable gates. Use stage-appropriate checks; for large assemblies use conservative bounding-volume sweep/pruning, cache repeated part definitions/transforms, run exact intersection on every candidate and record coverage. Never skip a collision pair without a geometric proof or hide exceptions. Use tool-supported swept volumes, contact solids and continuous collision checks for movement; sample poses adaptively as a development screen only.

Deliver files only after actual creation and readback, with source/parameters, native model if available, exchange exports, evidence and scope-specific status. For physical products, label engineering or manufacturing gates unresolved even when a CAD-only stage is complete.
