# MEKRIN Mechanical Engineering

## New: MEKRIN Studio v5 — independent mechanical CAD workspace

[Download MEKRIN Studio v5](MEKRIN_Studio_v5.zip) · [Installation, capabilities and limitations](MEKRIN_STUDIO_V5.md)

Extract the ZIP, double-click `SETUP_MEKRIN.bat` on Windows (Python 3.12 required), then launch with `START_MEKRIN.bat`. Edit dimensions and build real STEP models with review PDF/DXF drawings, BOM and nominal cut lists. Includes bolted and riveted joints, rivet nuts, double fillet welds, RHS frames and mounting plates. Optional AI provider planning requires separate API access; no API key is needed for manual templates. The previous v4.1 skill and full engine remain available and unchanged. Review only, not authorized for manufacture.

---

# MEKRIN Mechanical Engineering — Universal v4.1

**Install MEKRIN in an AI with one file.** No local LLM, AI API key, SolidWorks, or manual project setup for loading the instructions.

## Start in 3 steps

1. Choose **one** file below and download it (use GitHub's download/raw control).
2. Upload it to your AI, or copy its contents if file upload is unavailable.
3. Say: **"Use MEKRIN for my mechanical engineering design."**

| Your AI supports | Download | How to use |
|---|---|---|
| Ordinary chat, documents, Gems, custom instructions | [**MEKRIN.md**](MEKRIN.md) | Upload or paste into the AI. No Python or ZIP required. |
| Native Agent Skills import | [**MEKRIN_Universal_Skill_v4.1.zip**](MEKRIN_Universal_Skill_v4.1.zip) | Upload as a custom skill, or extract its folder into the host's supported skills directory. |
| Python code execution | [**MEKRIN.py**](MEKRIN.py) | Upload or run the single-file engineering toolkit. Start with python MEKRIN.py doctor. |

**The Markdown file works as an instruction document wherever the AI can read files or text and includes the complete original v4 reference appendix; it does not create new CAD or FEA capabilities.** The skill ZIP contains the same workflow and executable engineering scripts. The Python file embeds the complete engine/source, examples and reference schemas, without fetching code from the internet. Platforms have different upload, skill and execution capabilities; no installer can enable functionality the host does not expose.

## Quick prompt

> Use MEKRIN for this task. Freeze independent design intent, verify real parts, materials and mounting interfaces, create accurate CAD with the tools you actually have, check geometry, interference, motion, feasibility and manufacturing, and return real STEP/PDF/DXF/BOM when available. Tell me which checks are blocked or not run.

## Single-file Python (optional)

The launcher uses a fresh temporary extraction of its own checksum-verified source. It never changes your AI settings, automatically installs libraries, or requires an API key. Guide, reference and non-CAD planning work on compatible Python without the CAD libraries.

    python MEKRIN.py guide
    python MEKRIN.py doctor
    python MEKRIN.py example --out example-input
    python MEKRIN.py plan example-input/project.json
    python MEKRIN.py demo --out my-demo
    python MEKRIN.py run example-input/project.json --out my-result
    python MEKRIN.py verify my-result/run-report.json
    python MEKRIN.py test --cad

All output folders must be fresh. For exact CAD/FEA, the AI or machine must have required Python libraries: Python 3.12 was tested. If missing, you can extract the source and dependency list, then install explicitly in a compatible environment:

    python MEKRIN.py extract --out mekrin-kit
    python -m pip install -r mekrin-kit/requirements-cad.txt

The next run uses the libraries of that Python interpreter. Do not install packages in a restricted environment without authorization. If the host cannot execute CAD, ask it to prepare project JSON, and use the launcher on a capable machine. No fake output or automatic engineering signoff.

## Validation and limitations

V4.1 is a portable installation and launcher update using the tested v4.0 engine. All 33 original non-entry skill files were verified byte-for-byte against v4.0, and the original entry instructions are retained unmodified as an additional reference. The new entry point does not reduce the engineering checks. The complete engineering suite contains advanced B-rep parts, explicit datum placement, all-pair interference screening, bounded linear tetrahedral solvers, assembly/review drawings, manufacturing screening, BOM and revision evidence. The catalogue is not a comprehensive verified supplier database; this is not a universal arbitrary CAD/CAE solver, and no comparison against a specific AI model is claimed. All results require appropriate engineering review for real use.

## Previous releases

- [V4 release notes](MEKRIN_V4_RELEASE.md)
- [V4 full source and tested demo](MEKRIN_Engineering_v4.zip)
- [V4 native skill ZIP](MEKRIN_Claude_Skill_v4.zip)
- [V4 portable source installer](MEKRIN_Mechanical_Engineering_Skill_v4.py)
- [V3 release notes](MEKRIN_V3_RELEASE.md)
- [V3 source](MEKRIN_Engineering_v3.zip)
- [Historical v2 source](mekrin-mechanical-engineering)
- [Historical benchmarks](benchmarks)

No licence has been assigned. The historical unversioned source and tests remain for compatibility; use the v4.1 files above for the latest portable experience.
