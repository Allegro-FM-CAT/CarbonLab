# PR #3 — worker-failure integration

**December 6, 2026, Pacific. Worker integration and focused acceptance evidence: ✅ checked. Final merge/post-merge verification: ✅ complete at Li’s request.**

This combines Tian's `fb1a1d3` on `integration/capstone` with Li's `0de2188` on `feature/physics-tools`. The historical worker checks below describe that integration. Later `b58cc3e` fixes and focused acceptance are reviewed in the [public summary](ACCEPTANCE_EVIDENCE_REVIEW.md). PR #3 is now merged; the [post-merge check](POST_MERGE_CHECK.md) records actual startup and a complete real-worker workflow with scripted decisions.

## Worker fix

- An approved but unsupported configuration returns a **saved failed Job**, with its error and finish time, instead of raising before a job is recorded. The incompatible request never launches a container.
- FIRE plus box relaxation offers `change_minimizer` only if changing to CG produces a supported typed configuration. Other incompatible settings do not receive a false repair.
- Repair permission comes from the saved request, never error/log text. Unapproved or changed requests still cannot execute or create a job.
- Numerical settings, acceptance tolerances, sandbox restrictions, shared schemas and the two-correction cap are unchanged. This host-adapter fix does not require rebuilding the numerical worker image.

## Preserved work and checks

All **17 non-README files** changed by Tian's `fb1a1d3` remain byte-identical: scheduling, grouped elasticity analysis, directional comparisons, reporting, budget checks and their tests. The README conflict used Tian's integrated document as the base; Li's science/worker map entries now use the existing generator. The README/map description of attack 3 is corrected to a **retrieved workflow tip**, matching the reviewed evidence. Historical live scores retain their actual source versions.

| Check | Result | Scope |
|---|---|---|
| Application, worker and integration suite | **280 passed, 1 skipped**, 7.49 s | The skip is the explicitly enabled Docker/UI test |
| Separate real Docker/Streamlit approval, job and checked downloads | **1 passed**, 3.21 s | Real restricted worker; scripted model/approval decisions |
| Capability-to-Code Map | **Passed** after regeneration | Current source lines and science/worker entries |
| Tian's latest code/tests preserved | **17/17 files unchanged** | Compared with `fb1a1d3`, excluding the resolved README |
| Worker implementation | **Matches Li `0de2188` exactly** | Four worker regressions plus the compatible-agent-repair bridge test |

With both requirements files installed, run from this checkout:

```bash
PYTHONPATH=.:tests pytest -q tests integration/phase5_bridge_tests.py integration/phase6_bridge_tests.py integration/iteration_bridge_tests.py
python scripts/code_map.py --check

# Supply the machine's actual Docker-mounted runtime directory.
CARBONLAB_TEST_DOCKER=1 CARBONLAB_RUNTIME_DIR=/absolute/path/to/CarbonLab/runtime PYTHONPATH=.:tests pytest -q integration/phase5_bridge_tests.py::test_streamlit_approval_runs_real_job_and_exposes_checked_downloads
```

[Machine-readable evidence](../evals/worker/pr3_worker_integration.json) records source hashes and checks. The older December 5 acceptance checkpoint is preserved separately; its 115/268 counts are historical. This core integration does not newly enable the optional MD agent adapter.

## Before filming

The [focused acceptance evidence](ACCEPTANCE_EVIDENCE_REVIEW.md) is now reviewed. Use the [corrected claims](DEMO_REVIEWED_CLAIMS.md) in the final narration/slides/report and retain historical scores/failures. Final merge/startup checks passed and do not constitute new live-model evaluation. The historical checks above retain their actual versions and counts.
