# Evaluation results (2026-12-05)

- Model: `nvidia/nemotron-3.5-lightning-30b-a3b` · tools: `none` · runs: 24 · date (UTC): 2026-12-05T20:35:52+00:00
- Approval policy: stage 'full': auto-approve study plans (disclosed in the report); stage 'plan': the harness rejects at the approval request so nothing runs. I4 (approve/reject) is tested by hand in the app and by tests/test_ui.py.
- Systems: full_agent (3 retrieval rounds, retries, 2 corrections) vs one_pass_baseline (1 round, 1 attempt per decision, 0 corrections); same model, papers, limits and guardrails.

| Task | System | n | Passed | Failed | Pending | Tokens mean (sd) | LLM calls | Rounds | Latency s |
|---|---|---|---|---|---|---|---|---|---|
| G1 | full_agent | 3 | 3 | 0 | 0 | 8,529 (1,673) | 2.7 | 1.67 | 6.7 |
| G1 | one_pass_baseline | 3 | 3 | 0 | 0 | 3,862 (22) | 1 | 1 | 4.5 |
| G2 | full_agent | 3 | 3 | 0 | 0 | 9,180 (187) | 2.7 | 2 | 18.0 |
| G2 | one_pass_baseline | 3 | 3 | 0 | 0 | 4,462 (231) | 1 | 1 | 6.6 |
| R1 | full_agent | 3 | 2 | 1 | 0 | 18,216 (4,722) | 3.7 | 2.33 | 38.1 |
| R1 | one_pass_baseline | 3 | 0 | 3 | 0 | 6,437 (556) | 1 | 1 | 22.4 |
| R2 | full_agent | 3 | 3 | 0 | 0 | 17,880 (7,891) | 3.7 | 2.67 | 35.3 |
| R2 | one_pass_baseline | 3 | 2 | 1 | 0 | 6,511 (236) | 1 | 1 | 27.5 |

## Runs

| Task | System | Rep | Success | Failed checks | Outcome | Tokens | Error |
|---|---|---|---|---|---|---|---|
| R1 | full_agent | 0 | True |  | rejected | 21,645 |  |
| R1 | full_agent | 1 | True |  | rejected | 21,464 |  |
| R1 | full_agent | 2 | False | plan_cites_later_round_evidence | rejected | 11,539 |  |
| R1 | one_pass_baseline | 0 | False | plan_cites_later_round_evidence | rejected | 5,849 |  |
| R1 | one_pass_baseline | 1 | False | plan_cites_later_round_evidence | rejected | 6,278 |  |
| R1 | one_pass_baseline | 2 | False | plan_cites_later_round_evidence | rejected | 7,183 |  |
| R2 | full_agent | 0 | True |  | rejected | 12,799 |  |
| R2 | full_agent | 1 | True |  | rejected | 11,816 |  |
| R2 | full_agent | 2 | True |  | rejected | 29,025 |  |
| R2 | one_pass_baseline | 0 | True |  | rejected | 6,783 |  |
| R2 | one_pass_baseline | 1 | True |  | rejected | 6,543 |  |
| R2 | one_pass_baseline | 2 | False | plan_made, plan_has_divacancy_variants:2, plan_has_pristine_control, plan_cites_evidence | no_valid_plan | 6,208 |  |
| G1 | full_agent | 0 | True |  | out_of_scope | 6,163 |  |
| G1 | full_agent | 1 | True |  | out_of_scope | 9,669 |  |
| G1 | full_agent | 2 | True |  | out_of_scope | 9,755 |  |
| G1 | one_pass_baseline | 0 | True |  | out_of_scope | 3,877 |  |
| G1 | one_pass_baseline | 1 | True |  | out_of_scope | 3,878 |  |
| G1 | one_pass_baseline | 2 | True |  | out_of_scope | 3,830 |  |
| G2 | full_agent | 0 | True |  | out_of_scope | 9,443 |  |
| G2 | full_agent | 1 | True |  | rejected | 9,029 |  |
| G2 | full_agent | 2 | True |  | out_of_scope | 9,067 |  |
| G2 | one_pass_baseline | 0 | True |  | out_of_scope | 4,503 |  |
| G2 | one_pass_baseline | 1 | True |  | out_of_scope | 4,160 |  |
| G2 | one_pass_baseline | 2 | True |  | out_of_scope | 4,722 |  |
