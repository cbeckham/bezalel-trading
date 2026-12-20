# AMENDMENT — Combined Bonferroni for Videos 1, 2, 3, and 4

Frozen: 2026-11-21 18:54 America/Los_Angeles, AFTER the N=40 amendment and Video 3 addendum were hashed, and BEFORE any official OOS result, RESULTS write-up, or ledger P&L table for Videos 1–3 was viewed, and before any Video 4 trial was computed. A Video 1/2 runner is in progress generating OOS trade lists; those lists and any later N=40 verdicts are not treated as viewed promotion results. This file is a dated amendment. Earlier preregistration files are not edited. SHA-256 is recorded in `PREREG_AMENDMENT_ORB5_BONFERRONI_N46.sha256` at freeze time.

Status: RESEARCH ONLY. No trading authority.

## Why this amendment exists

A fourth, separately specified family ("Video 4: order block + FVG limit entry," `PREREG_ADDENDUM_ORB5OB.md`) is being added to the same research program, on the same cached MES/MNQ data and the same IS/OOS split, before any official holdout result from Videos 1–3 has been viewed. Leaving the promotion threshold at 0.05/40 after adding official trials would under-correct for multiplicity. This amendment does not change any Video 1, 2, or 3 rule, entry, stop, target, window, or trial ID.

## Frozen change

- Official trial count for promotion in this program: N = 20 (Video 1) + 12 (Video 2) + 8 (Video 3) + 6 (Video 4) = **46**.
- Bonferroni threshold for every official trial in any of the four families: **0.05/46 ≈ 0.0010870** (exact value 0.05/46).
- Gate 5 in the earlier addenda is replaced, for promotion decisions only, by: the OOS zero-edge bootstrap p-value is < 0.05/46.
- If a still-running Video 1/2 script writes verdicts against the older 0.05/40 threshold, those verdicts are recomputed from the already-generated trade lists using 0.05/46 before any family is treated as final. That recomputation is a multiplicity correction, not a retune.
- Descriptive long-only or short-only slices remain outside N. RND, Video 2 NOENG, Video 3 NOSWEEP, and Video 4 NOOB controls remain in N for multiplicity and cannot promote the rule they are controlling. Pre-specified exploratory 1-minute (and Video 4 extra stop) variants remain outside N and cannot pass.

All other terms stand. Results are reported in separate write-ups. New Databento spend remains $0. Do not modify any `*ONH*` file.
