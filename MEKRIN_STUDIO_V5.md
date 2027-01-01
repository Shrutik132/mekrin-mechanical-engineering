# MEKRIN Studio v5.0.0 — standalone mechanical engineering workbench

A local, independent application that keeps the MEKRIN v4.1 engineering engine and adds a connection design workspace. It opens in your normal web browser, without requiring SolidWorks, Fusion, a ChatGPT session or a local language model.

## Install on Windows (first use)

1. Extract the whole `MEKRIN_Studio_v5.zip` to a normal writable folder, e.g. `C:\MEKRIN_Studio`.
2. Install 64-bit Python 3.12 if absent. The Python launcher must recognize `py -3.12`. If necessary, install with `py install 3.12` in a supported Python install manager, or get Python 3.12 from python.org.
3. Double-click **SETUP_MEKRIN.bat**. This creates a dedicated virtual environment, installs the pinned CAD libraries, checks imports, then launches MEKRIN Studio. Internet is needed for the initial dependency install.
4. On subsequent sessions double-click **START_MEKRIN.bat**. Leave the terminal open while using Studio; Ctrl+C stops the server.
5. Your projects are stored in your home folder under `MEKRIN_Workspace`. The current project and individual output files can also be downloaded inside Studio.

Linux/macOS: with Python 3.12 installed, use `bash setup.sh`, subsequently `bash start.sh`. Actual native dependency availability varies by OS/architecture. Tested on the supplied Linux Python 3.12 runtime; Windows launcher not run on Windows.

## Start designing

- **Connections:** choose a bolted lap joint, solid riveted lap joint, formed rivet nut, double fillet T-joint, RHS frame, or machined plate. Edit the dimensions and click Build model. All defaults are illustrative.
- **Viewport:** rotate by dragging; use wheel to zoom; front/top/isometric, fit, isolate/highlight and explode aid inspection.
- **Files:** STEP assembly, individual occurrence files, local-datum fabricated-part STEP files, orthographic part review PDF/DXF, assembly review PDF/DXF, BOM, nominal cut list, functional dimension report, and geometry validation report.
- **Strength screening:** optional direct-load, user-input allowable stresses and explicit data source. This is not code-based structural sizing or a safe working load certification.
- **AI proposal:** choose OpenAI, Anthropic or Gemini, enter a supported exact provider model ID and API key, enter the design brief, opt in to sending it, generate and review a typed proposal. Then apply dimensions and build. The supported AI proposal schemas are limited to the six connection templates. The key is not saved, sent to the configured provider only, and cleared from the UI. API access and billing are separate from consumer subscriptions.
- **Other AI assistants / complex projects:** copy the engineering planning prompt, or use the full unchanged `engine/SKILL.md` and `docs/MEKRIN.md` with your assistant. For the broader v4 engine, create a declarative project bundle containing root `project.json` and referenced inputs. Import the ZIP or JSON map using **Import project**. Try the provided v4 project example in the same dialog first. No arbitrary AI-written Python is executed by Studio.
- **CLI:** the embedded `engine/scripts/project_engine.py` and original skill documentation remain available; run `python engine/scripts/doctor.py --cad` to check the CAD runtime.

## Scope and limits

This is a development release, not a complete commercial CAD replacement or a signed engineering release. Geometry validation checks actual STEP readback, part count, labels, volumes, placements, exact solid overlap, hole position/size, part drawing intent and nominal fit checks. Zero positive intersections is not proof of installability, tolerance stack, physical mounting or motion clearance. The preserved v4 engine supports broader parametric and assembly workflows within its documented bounds.

Fastener library uses generic user-dimensioned envelopes, not certified ISO/AS/NZS hardware or supplier-authenticated catalogues. Threads are cosmetic, formed rivets/rivnuts are simplified, and weld beads are idealized. RHS corners are sharp with nominal tube dimensions. Welding procedure, inspection, fatigue, preload, installation tool access, tolerance and engineering code compliance require real evidence. CAD drawings are review drawings; they are not CNC-ready contours, full production GD&T, WPS sheets or automatic weld-symbol compliance. Native full feature-tree editing, unrestricted AI-to-CAD, native global kinematics, full FEA, verified NZ supplier catalogues and BIM/Revit are not added by this release. No claims of parity with established CAD software or of accuracy relative to another AI are made.

All models/reports remain **NOT_AUTHORIZED** for manufacturing until independent engineering review.

## Tests

Read `tests/studio-test-log.txt` for actual test results. To rerun locally in the installed environment: `python -m unittest discover -s tests -v` (use the virtual environment Python). Native API provider calls are mocked during tests and no real provider keys/billing are used. The browser client source is syntax-checked; interactive browser rendering has not been independently tested in this environment.
