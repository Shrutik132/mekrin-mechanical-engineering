# MEKRIN comparative CAD benchmark v2

Three independent geometry exercises: CNC-style plate with four through holes and blind pocket (27 nominal checks), stepped turned shaft with a blind bore (19), and two-occurrence base/pin assembly (25). The tests exercise actual STEP geometry readback, feature dimensions, datum position, solid/occurrence identity, volume, void/material and a static interference screen. They do not validate engineering performance, machining tolerances, materials, physical attachment or continuous motion.

Run from the repository root after installing the optional local CAD requirements:

    python benchmarks/MEKRIN_Benchmark_v2.py --self-test
    python benchmarks/MEKRIN_Benchmark_v2.py --prompt

Use exactly the same prompt for each condition. Run separate fresh conversations with the same precise displayed AI model/version, CAD/export tools, reasoning settings and time budget. Baseline: no MEKRIN instructions. With-MEKRIN: enable the v2 skill. Record actual generation/export time, any retries, model and tool availability. Use a minimum of three separate trials when practical; disclose sample size, any missing export, interruptions, and failure rather than replacing failed tests with better-selected runs. Do not expose the scorer or reference generator to the model before it produces a file. If a STEP cannot be produced, report no-export; do not substitute a manually repaired geometry or an unrelated reference model. An assembly that loses occurrence structure fails the corresponding checks. If the platform does not support automatic generation or export of an assembly, describe that limitation; compare capability separately from output quality.

Score each untouched output with the independent local evaluator (use a fresh report name for every run):

    python benchmarks/MEKRIN_Benchmark_v2.py --case plate --step plate.step --condition baseline --model <exact-model> --seconds 60 --out baseline-plate-r1.json
    python benchmarks/MEKRIN_Benchmark_v2.py --case plate --step plate.step --condition with-mekrin --model <exact-model> --seconds 60 --out mekrin-plate-r1.json

Repeat for shaft and assembly. Here 60 seconds is illustrative; enter your actual measured time or omit it. Never infer provider performance from self-tests. A nominal case passes only when all independently specified geometric checks pass **and** the static screen is clear. Report counts and denominators, static screen result, no-export and error cases, and elapsed time. Compare paired results and do not claim general superiority from these synthetic exercises alone. Review the actual artifacts and unresolved real-world requirements separately.

Local self-test: reference plate 27/27, shaft 19/19, assembly 25/25, all static screens clear; an unmachined wrong plate was rejected with only 12/27 valid checks. These are reference-scoring checks, not Claude results.
