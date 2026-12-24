# MEKRIN v2 — paired live Claude CAD benchmark

Date: 2026-12-25 (user local date). Model: Claude Sonnet 5.6 Medium (Free).

## Method

One fresh chat for each case and condition. Identical frozen geometry briefs; MEKRIN disabled for baseline and v2 explicitly invoked for treatment. Both conditions used Claude's available code-execution and artifact facilities. All six actual STEP files were recovered from the generated file viewer's Copy control when normal download was not available; no geometry was regenerated, repaired or replaced by the evaluator. Each source script was captured separately. The same MEKRIN Benchmark v2 scorer independently imported and inspected the six exports using build123d 0.10.0 / Open CASCADE. Source scripts were verified as captured, not rerun. The chosen CAD authoring library differed between conditions: CadQuery for baseline, build123d for treatment.

## Results

| Case | Baseline | With MEKRIN v2 | Static baseline | Static with MEKRIN |
|---|---:|---:|---|---|
| Plate | 27/27 | 27/27 | SCREEN_CLEAR | SCREEN_CLEAR |
| Shaft | 19/19 | 19/19 | SCREEN_CLEAR | SCREEN_CLEAR |
| Assembly | 25/25 | 25/25 | SCREEN_CLEAR | SCREEN_CLEAR |
| **Total** | **71/71** | **71/71** | **3/3 clear** | **3/3 clear** |

Both conditions exported valid solids with the intended occurrence counts (one plate, one shaft, two assembly occurrences). Static screening reported no positive-volume overlaps or disconnected groups at configured thresholds. This is a ceiling-effect result: no nominal geometry performance improvement was demonstrated. It is evidence of MEKRIN interoperability with the tested model, not model retraining or a claim of superiority.

## Scope and limitations

- One trial per case/condition; no statistical confidence, no latency or cost conclusion, and no validation on Opus, Gemini or other models.
- Fresh ordinary chats, not isolated accounts. Test order was not randomized; prior conversation context/memory cannot be completely ruled out. CAD authoring libraries differed, so the comparison is an end-to-end workflow comparison, not a controlled model-only experiment.
- Checks are for frozen nominal geometry and static checks only. They do not establish engineering feasibility, fits/tolerances, full motion clearance, standard component availability, structural capacity, manufacture or drawing release.
- STEP is not a native parametric feature/mate tree. Editable Python generators accompanied the static STEP exports.
- Next benchmark: add mounting/contact graph, motion-range clearance, component catalogue evidence, manufacturing/tolerance/inspection gates and drawings, plus deliberately ambiguous and erroneous prompts before claiming a performance advantage.

## Raw STEP SHA-256

| Artifact | SHA-256 |
|---|---|
| baseline_assembly.step | `2fcaed54f2cab4303d8ab29932ab81be1fffdde43e040861ad2c1bc91565dcd0` |
| baseline_plate.step | `b114a3d4295f63d62992d9b66dfd3a61f34931f0e1ea83c3bc799990c936c86a` |
| baseline_shaft.step | `1ebfcf4058ea7f4c67682795ef7686bd0b512383f3a2bf9d26458ee7306f39a1` |
| mekrin_assembly.step | `51212fc3addf92431f1bfd8cf55fa557670a245cdd0ef0a27b849704bce2a52d` |
| mekrin_plate.step | `8012b7cfffb070ab67b27610c0cf3a7b4f8649df3d1e315528a031f6d36838ab` |
| mekrin_shaft.step | `095a61463374ea99b03c34198a518993a15dca9f9d54a65112dd2ebe4f60c8b6` |

## Frozen prompts

### Plate

Return a real editable CAD model where supported plus an exported STEP file. All coordinates and dimensions in mm. Geometry exercise only, no engineering release. Do not add fillets, chamfers, holes, or features not specified. If you cannot actually export STEP, say so. Report any limitations. Create a mounting plate exactly 80 by 50 by 10. Its lower corner is (0,0,0), X is length, Y is width, Z is thickness. Four diameter 8 through holes, parallel Z, centered at (12,10), (68,10), (12,40), (68,40). A centered blind cylindrical pocket diameter 24 starts at Z=10 and ends at Z=4; its axis is (40,25). Deliver as plate.step.

### Shaft

Return a real editable CAD model where supported plus an exported STEP file. All coordinates and dimensions in mm. Geometry exercise only, no engineering release. Do not add fillets, chamfers, holes, or features not specified. If you cannot actually export STEP, say so. Report any limitations. Create one coaxial stepped shaft along Z. Axis at X=0,Y=0. Z=0 to 18 diameter 30; Z=18 to 50 diameter 20; Z=50 to 65 diameter 14. Drill a diameter 6 blind axial bore from Z=65 to Z=55, flat-bottom. Keep shoulder planes sharp. Deliver as shaft.step.

### Assembly

Return a real editable CAD model where supported plus an exported STEP file. All coordinates and dimensions in mm. Geometry exercise only, no engineering release. Do not add fillets, chamfers, holes, or features not specified. If you cannot actually export STEP, say so. Report any limitations. Create a two-occurrence static assembly, BASE first and PIN second, retaining separate part identities. BASE is a rectangular 60 x 40 x 12 block with min corner (0,0,0) and a diameter 12 through hole centered (30,20) along Z. PIN is a single solid with coaxial shank diameter 11.8 extending Z=0 to 12 and head diameter 20 extending Z=12 to 16. Both axes are (30,20); head underside seats on the base top. No other features. Deliver assembly.step. Do not fuse the two parts. This is a CAD assembly exercise, not a validated pin joint or production design.

