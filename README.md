# LLM workflow research — synthetic experiments
Python standard-library prototypes for conservative context routing and evaluation harness preparation. AI-assisted personal research, December 2026.

## What is included
- `r8_prototype.py`: log filtering, limited AST-based symbol retrieval, state compaction, skill-manifest selection and fallback on unsupported input. Its tests use synthetic fixtures.
- `r9_harness.py`: six synthetic repair-task specifications and four prompt variants; tighter heartbeat filtering, content digest references and explicit requirements.
- `r8_results.json` and `r9_results.json`: archived results from prior experiments, not regenerated during packaging.

## Archived observations

| Stage | Tests reported | Failures reported | Input bytes | Output bytes | Reduction |
| --- | ---: | ---: | ---: | ---: | ---: |
| R8 | 10 | 0 | 68,942 | 8,323 | 87.93% |
| R9 A baseline | 8 | 0 | 67,993 | 67,993 | 0% |
| R9 B | same suite | — | 67,993 | 19,513 | 71.30% |
| R9 C | same suite | — | 67,993 | 20,107 | 70.43% |
| R9 D | same suite | — | 67,993 | 19,975 | 70.62% |

**These are byte counts on synthetic fixtures, not LLM token savings, quota savings, cost savings or proven answer quality.** R9 records zero LLM runs and no quality score. Variant C is a reference contract, not a connected retrieval tool; D uses a fixed instruction. There is no persistent memory system.

## Reproduction (optional)
Use Python 3 with no third-party dependencies. In a disposable directory, run `python r8_prototype.py` and then `python r9_harness.py`. They generate or overwrite result JSON next to the scripts, including the synthetic r9_cases.json; preserve archived results before running. Do not pass untrusted code to the test fixtures. The R8 unit test executes its own generated function fixture, not an external code sample.

## Limitations
Static analysis is deliberately narrow; conservative fallback is not completeness proof. R8's heartbeat prefix filter is overly broad; R9 introduces exact matching and regression tests. No real-world LLM A/B test, production deployment or new benchmark has been run as part of this packaging.

## Contributions and provenance
I defined the research goals, resource constraints and go/no-go criteria and reviewed reported results. AI assistants generated most of the prototype code, tests and experimental outputs. Historical reported results were reviewed; no new experiments were executed for this publication. The four included files are transcribed from the saved project artifacts; historical results are preserved. The initial bundle focused on R8–R9; the archive section below adds selected earlier stages.

No open-source license has been assigned.

## Earlier synthetic experiment archive (R2/R3)
- [`archive/sandbox_r2.py`](archive/sandbox_r2.py) and [saved results](archive/sandbox_r2_results.json): synthetic log incidents, direct symbols, oracle skill routing and communication byte accounting. Block filtering retained 30/30 synthetic causes; the naive ERROR-only filter retained none.
- [`archive/sandbox_r3.py`](archive/sandbox_r3.py) and [saved results](archive/sandbox_r3_results.json): synthetic mixed logs, static dependency retrieval and explicitly labeled state compaction. Structured filtering retained 60/60 synthetic causes; dynamic dispatch fell back to full context.

These earlier artifacts are preserved verbatim, including their historical hardcoded `/mnt/data/` result paths. Treat them as read-only archives; do not execute unchanged outside their original disposable environment. No model calls, dependencies or reruns were made during release. R6's standalone fixed-fixture regression experiment is documented with original source and saved results in [AI model evaluation](https://github.com/KamisatoKarin/ai-model-evaluation). R1, R4–R5 standalone scripts, R7 and R10 remain outside this bundle.
