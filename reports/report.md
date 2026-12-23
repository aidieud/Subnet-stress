# Subnet incentive stress-test report

Offline Yuma Consensus model (kappa=0.5 clip, bonds EMA, 41/41/18 split).
Seeded and reproducible; numbers are simulation, not chain data.

## honest baseline

- incentive_gini: 0.4269
- incentive_hhi: 0.0518
- clip_rate: 0.0451
- top_miner_pct: 10.8182

## validator-miner collusion (pump worst miner)

- target_quality: 0.0962

| bloc_stake | target_incentive | target_emission_pct | bloc_dividend | clip_rate |
|---|---|---|---|---|
| 0.0000 | 0.0024 | 0.0984 | 0.0500 | 0.0451 |
| 0.1000 | 0.0027 | 0.1115 | 0.0026 | 0.1081 |
| 0.2000 | 0.0032 | 0.1292 | 0.0031 | 0.1192 |
| 0.3000 | 0.0037 | 0.1530 | 0.0037 | 0.1388 |
| 0.4000 | 0.0048 | 0.1949 | 0.0047 | 0.1662 |
| 0.4500 | 0.0060 | 0.2472 | 0.0060 | 0.2173 |
| 0.5000 | 0.5656 | 23.1899 | 0.5642 | 0.2163 |
| 0.6000 | 1.0000 | 41.0000 | 0.9983 | 0.9477 |

## weight-copying validator (stale consensus replay)

- copier_dividend: 0.0507
- honest_dividend: 0.0500
- dividend_ratio: 1.0129
- cos_to_lagged_consensus_copy: 1.0000
- cos_to_lagged_consensus_honest: 0.9886

## Sybil miners (identity splitting, same output)


| power | sybils | sybil_capture_pct | honest_mid_pct |
|---|---|---|---|
| 1.0000 | 1 | 2.9513 | 2.9502 |
| 1.0000 | 2 | 5.6157 | 2.9502 |
| 1.0000 | 4 | 10.7700 | 2.9502 |
| 1.0000 | 8 | 19.4322 | 2.9502 |
| 1.0000 | 16 | 32.6799 | 2.9502 |
| 2.0000 | 1 | 2.4120 | 2.4187 |
| 2.0000 | 2 | 4.6162 | 2.4187 |
| 2.0000 | 4 | 8.9525 | 2.4187 |
| 2.0000 | 8 | 16.4196 | 2.4187 |
| 2.0000 | 16 | 28.3377 | 2.4187 |
| 4.0000 | 1 | 1.1413 | 1.1660 |
| 4.0000 | 2 | 2.2410 | 1.1660 |
| 4.0000 | 4 | 4.4228 | 1.1660 |
| 4.0000 | 8 | 8.5073 | 1.1660 |
| 4.0000 | 16 | 15.7369 | 1.1660 |

## lazy validators (uniform weights)


| lazy_stake | top10_quality_capture_pct | incentive_gini | lazy_dividend_each | honest_dividend_each |
|---|---|---|---|---|
| 0.0000 | 61.8983 | 0.4269 | None | 0.0500 |
| 0.2500 | 57.1988 | 0.3801 | 0.0440 | 0.0520 |
| 0.5000 | 43.2572 | 0.1786 | 0.0522 | 0.0478 |
| 0.7500 | 33.8169 | 0.0480 | 0.0524 | 0.0427 |
