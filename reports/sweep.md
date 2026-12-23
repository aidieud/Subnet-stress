# Subnet incentive stress-test report

Offline Yuma Consensus model (kappa=0.5 clip, bonds EMA, 41/41/18 split).
Seeded and reproducible; numbers are simulation, not chain data.

## kappa sweep: collusion capture vs honest distortion


| kappa | honest_clip_rate | honest_top_miner_pct | honest_gini | capture_at_30pct_stake | capture_at_40pct_stake | capture_at_45pct_stake | capture_at_50pct_stake | capture_at_55pct_stake | capture_at_60pct_stake | capture_at_70pct_stake |
|---|---|---|---|---|---|---|---|---|---|---|
| 0.3000 | 0.0241 | 10.7429 | 0.4243 | 12.7459 | 16.9976 | 19.1487 | 21.3271 | 23.4756 | 25.7567 | 30.8363 |
| 0.4000 | 0.0322 | 10.7626 | 0.4258 | 0.1586 | 17.3265 | 19.5072 | 21.8889 | 24.2068 | 27.1089 | 41.0000 |
| 0.5000 | 0.0451 | 10.8182 | 0.4269 | 0.1530 | 0.1949 | 0.2472 | 23.1899 | 41.0000 | 41.0000 | 41.0000 |
| 0.6000 | 0.0652 | 10.9306 | 0.4288 | 0.1598 | 0.2100 | 41.0000 | 41.0000 | 41.0000 | 41.0000 | 41.0000 |
| 0.7000 | 0.0855 | 10.8629 | 0.4310 | 0.1715 | 41.0000 | 41.0000 | 41.0000 | 41.0000 | 41.0000 | 41.0000 |

## beta sweep: copying/lazy dividend vs bond penalty


| beta | copier_dividend_ratio | lazy75_dividend_each | honest75_dividend_each | lazy75_top10_capture_pct |
|---|---|---|---|---|
| 0.0000 | 1.0032 | 0.0511 | 0.0468 | 33.8169 |
| 0.2500 | 1.0080 | 0.0517 | 0.0449 | 33.8169 |
| 0.5000 | 1.0129 | 0.0524 | 0.0427 | 33.8169 |
| 0.7500 | 1.0180 | 0.0533 | 0.0403 | 33.8169 |
| 1.0000 | 1.0231 | 0.0542 | 0.0374 | 33.8169 |
