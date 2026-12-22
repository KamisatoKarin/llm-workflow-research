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
I defined the research goals, resource constraints and go/no-go criteria and reviewed reported results. AI assistants generated most of the prototype code, tests and experimental outputs. Historical reported results were reviewed; no new experiments were executed for this publication. The four included files are transcribed from the saved project artifacts; historical results are preserved. R1–R7 and R10 are not included in this selected evidence bundle.

No open-source license has been assigned.
