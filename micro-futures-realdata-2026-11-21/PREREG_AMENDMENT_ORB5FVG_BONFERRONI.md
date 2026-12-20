# AMENDMENT — Combined Bonferroni for Video 1 and Video 2 opening-candle FVG families

Frozen: 2026-11-21 18:42 America/Los_Angeles, AFTER `PREREG_ADDENDUM_ORB5FVG.md` was hashed and BEFORE any official, control, or exploratory P&L for either the Video 1 or Video 2 family was computed or viewed. This file is a dated amendment. The original Video 1 addendum is not edited. SHA-256 is recorded in `PREREG_AMENDMENT_ORB5FVG_BONFERRONI.sha256` at freeze time.

Status: RESEARCH ONLY. No trading authority.

## Why this amendment exists

A second, separately specified family ("Video 2: FVG retest + engulfing," `PREREG_ADDENDUM_ORB5FVG2.md`) is being added to the same research program, on the same cached MES/MNQ data and the same IS/OOS split, before any result from Video 1 has been viewed. Leaving Video 1's threshold at 0.05/20 after adding official trials would under-correct for multiplicity. This amendment does not change any Video 1 rule, entry, stop, target, window, or trial ID.

## Frozen change

- Official trial count for promotion in this program: N = 20 (Video 1, `PREREG_ADDENDUM_ORB5FVG.md`) + 12 (Video 2, `PREREG_ADDENDUM_ORB5FVG2.md`) = **32**.
- Bonferroni threshold for every official trial in either family: **0.05/32 = 0.0015625**.
- Gate 5 in both addenda is replaced, for promotion decisions only, by: the OOS zero-edge bootstrap p-value is < 0.0015625.
- Descriptive long-only or short-only slices remain outside N. RND trials remain in N for multiplicity and remain ineligible for Independent Review as trading rules. NOENG (Video 2 retest-without-engulfing) is an official control in N; it may be logged as SURVIVES/MARGINAL/REJECT under the same gates for bookkeeping, but it cannot promote the engulfing rule, and a passing control without a passing engulfing trial is not a Video 2 endorsement.

All other Video 1 and Video 2 terms stand. Results are reported in separate write-ups. New Databento spend remains $0. Do not modify any `*ONH*` file.
