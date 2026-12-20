# VIX panic v2 audit

## Rule fix
Primary uses **severity latch** (flat/base/panic). Panic weight stays at w_hi until VIX<=exit.
`V_dynamic_resize_*` preserves old downgrade behavior as a named variant.

## Handcheck
See handchecks.json — exit_open only when prior close VIX<=exit.
Primary downgrade sells to 0.5: should be 0.

## VIX source
Official CBOE CSV https://cdn.cboe.com/api/global/us_indices/daily_prices/VIX_History.csv through 2026-11-04.
Close used = CBOE daily CLOSE (not futures SOQ). Pre-2003 = back-calculated modern VIX, not VXO.

## Event study
`independent_cd_ge_horizon`: cooldown >= forward horizon (non-overlapping return windows).
`overlapping_descriptive_cd63`: old 63-day spacing; return windows may overlap — descriptive only.
Baseline: all rolling eligible starts + 12m phase-sensitivity file.
