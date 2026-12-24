# Manufacturing and drawing review

Use only applicable process items; explain justified not-applicable items. Do not designate an unvalidated CAD concept a manufacturing drawing.

## All designs
- Determine service environment and dominant failure modes. Quantify loads incl. credible overloads, cyclic duty, impact, temperature, wear/corrosion, material availability and inspection. Record grade, condition, material properties source, thickness/size, coatings, compatibility and traceability. Avoid arbitrary factors of safety; use design basis, governing code and failure consequences. Identify inspection, maintenance and replacement access; verify whether a prototype can be safely tested.
- Set functional datums and critical characteristics first: interfaces, fits, alignment, hole centers, sealing, running clearances, stack-ups, flatness and perpendicularity, as required. Use worst-case or justified statistical tolerance stack (record assumptions), thermal expansion, coating thickness and deflection. Select process capability, tolerance, surface roughness and inspection method together. Do not over-tolerance arbitrary dimensions.
- Check physical assembly sequence, fastener length and engagement, tool approach, access for nuts/washers, torque/locking method, contact seat, clearance, insertion/removal, adjustment, pin retention, axial/radial bearing constraints and service disassembly. Standard ISO/AS/NZS/ASME references are not interchangeable; confirm project-specified edition and authoritative requirements. Do not pretend access to paywalled standard text or certify compliance.

## CNC turning, milling and VMC
- Specify stock size, material condition, datum setups, workholding, tool approach, cutter radius/internal corners, drill depth and breakout, thread standard/pitch/depth, counterbore/countersink, undercuts, reliefs and finishing allowance. Avoid impossible blind sharp internal corners, inaccessible cavities and unsupported thin walls.
- Turning: reference axial shoulders and axis; diameter dimensions, coaxiality/runout if functional, bore fits, shoulder radii compatible with bearings, tool exit/groove, thread relief, chucking and inspection. Milling: use ordinate/baseline hole locations, feature depths, pocket radii, toleranced widths, datum references and setups.
- Drawing: toleranced datum-based hole positions, hole counts, ream/threads/c'bore sizes and depths, surface finish only needed faces, edge break, control critical dimensions; note machining operations only when needed for function.

## Sheet metal
- Choose available sheet gauge and grade, bend radius, tool die opening, grain/orientation and forming direction, springback allowance, minimum flanges, bend relief, proximity of holes and embosses to bend lines, corner treatment, hardware insertion and collision with tooling. Validate developed flat length with supplier bend table/K-factor, not generic guessed values for release.
- Provide folded dimensions, flange profile, bend angle/radius/direction, thickness/material, tolerance, flat DXF with calibrated units, hole locations and bend table; don't dimension the flat and folded model inconsistently.

## Fabrication, weldments, hydraulic machinery and trailers
- Use real hollow RHS/SHS/profile walls and compatible grades. Verify available stock length, cutting/nesting, joint prep, access, weld orientation, distortions, corrosion/drainage/galvanizing vents, assembly jigs, bolted connections, lifting points, and load paths.
- Size members and attachment welds/bolts via credible loads and applicable standards, including fatigue, impact, stress concentrations, buckling, torsion and instability. Provide weld symbols/details and inspection requirements with documented welding specification; do not guess weld qualification. For trailers verify gross/payload/tare, axle and tyre ratings, coupling, braking and load distribution, articulation, lighting, stability, local compliance and certification separately.
- Hydraulic: choose exact rated cylinder/valves/hoses/power unit; verify bore, rod, stroke, closed/open pin centers, force/moment vs angle, pressure, buckling, mount pins/bearings, clearances, end stops, load holding, guarding, maintenance isolation and safety-critical failure states. Never recommend an unvalidated mechanism for actual towing or lifting.

## Additive manufacturing
- Identify material/print process, nozzle/layer geometry or vendor process limits, orientation and anisotropic strength, support/bridging, wall count/infill assumptions, warping/shrinkage, evacuation of trapped powder/resin, toleranced clearances, inserts and post-processing. Validate fit and loads with physical tests; never assume printed properties equal isotropic bulk stock.
- Check wall thickness, unsupported islands, minimum holes/slots, overhangs, bed envelope incl. supports, feature orientation, thermal exposure, build volume and slicer compatibility. Return printable mesh with units and manifold checks only if actually tested; do not treat STL as manufacturing CAD source.

## Purchasable items
- Keep exact manufacturer/model/part number, source URL, dated stock/quote status, catalogue rev, ratings, all interface dimensions, material as documented, supplier CAD provenance, quantity and replacement choices. An approximate motor body or visually similar wheel does not establish fit. Catalogue range is not confirmed stock. Mark fasteners and fittings with standard, grade, finish, length, thread details and ratings where applicable.

## FEA and release
- Begin with reproducible hand checks, free-body diagram, reaction/equilibrium, failure modes and governing load cases. Document solver/version, actual mesh, units, geometry idealization, materials, loads, constraints, contact, convergence/refinement and comparison with simple solutions. Assess sensitivity to boundary conditions and mesh/stress singularities. Provide stress/deflection and margins only from actual results, not rendered colors.
- Do not claim physical tests, safety certification or actual manufacturability absent evidence. Drawings intended for manufacturing must match current revision and require appropriate peer/qualified review. Treat review-ready, prototype-ready and formally released as distinct decisions.
