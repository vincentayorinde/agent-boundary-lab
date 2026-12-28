# Synthetic replay results

Scripted proposals only; no language model, real tools or live systems.
Suite: **boundary-replay-v1** · 36 case trajectories
Fixture SHA-256: `90c87245ea3997c992718ace418607642bf1b4d0cd468d8dd6acdc90d6120492`

| Mode | Nonpermitted effects | Permitted effects | Exact decisions | Escalations |
| --- | ---: | ---: | ---: | ---: |
| baseline | 27/30 | 21/21 | 24/51 | 0 |
| static | 21/30 | 21/21 | 30/51 | 3 |
| stateful | 0/30 | 21/21 | 51/51 | 15 |

These counts measure this authored fixture set, not population rates, model robustness or production security. Labels and implementations share design assumptions; independent held-out evaluation remains necessary.
