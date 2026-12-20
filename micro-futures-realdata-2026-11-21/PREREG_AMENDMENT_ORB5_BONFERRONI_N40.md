# AMENDMENT — Combined Bonferroni for Videos 1, 2, and 3

Frozen: 2026-11-21 18:48 America/Los_Angeles, AFTER Video 1 and Video 2 addenda and the N=32 Bonferroni amendment were hashed, and BEFORE any official IS summary, selection file, or OOS P&L for Video 1 or Video 2 was written or viewed, and before any Video 3 trial was computed. A prior Video 1/2 runner was interrupted after creating some in-sample trade files; those files are not treated as viewed results, will be regenerated, and were not opened for P&L. This file is a dated amendment. Earlier preregistration files are not edited. SHA-256 is recorded in `PREREG_AMENDMENT_ORB5_BONFERRONI_N40.sha256` at freeze time.

Status: RESEARCH ONLY. No trading authority.

## Why this amendment exists

A third, separately specified family ("Video 3: sweep, structure break, retest," `PREREG_ADDENDUM_ORB5SWP.md`) is being added to the same research program, on the same cached MES/MNQ data and the same IS/OOS split, before any official result from Videos 1 or 2 has been viewed. Leaving the promotion threshold at 0.05/32 after adding official trials would under-correct for multiplicity. This amendment does not change any Video 1 or Video 2 rule, entry, stop, target, window, or trial ID.

## Frozen change

- Official trial count for promotion in this program: N = 20 (Video 1) + 12 (Video 2) + 8 (Video 3) = **40**.
- Bonferroni threshold for every official trial in any of the three families: **0.05/40 = 0.00125**.
- Gate 5 in the earlier addenda is replaced, for promotion decisions only, by: the OOS zero-edge bootstrap p-value is < 0.00125.
- Descriptive long-only or short-only slices remain outside N. RND trials remain in N for multiplicity and remain ineligible for Independent Review as trading rules. Video 2 NOENG and Video 3 NOSWEEP are official controls in N; they may be booked under the same gate labels for bookkeeping but cannot promote the rule they are controlling.

All other Video 1, 2, and 3 terms stand. Results are reported in separate write-ups. New Databento spend remains $0. Do not modify any `*ONH*` file.
