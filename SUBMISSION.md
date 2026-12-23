# Subnet Stress — HackQuest submission draft (prepared 2026-12-21, not submitted)

Track: Developer Tools. Deadline 22:59 Asia/Saigon 2027-01-19.
Still needed from Hoai: public GitHub repo access (aidieud), demo video upload.
All numbers below are offline seed-42 simulation, not chain data.

## Short pitch (one paragraph)
Subnet Stress is an offline stress tester for Bittensor subnet incentive
mechanisms. Before launch, a subnet owner simulates Yuma Consensus scoring
under collusion, weight-copying, Sybil splitting and lazy validators, sweeps
kappa/beta, and gets a reproducible Markdown+JSON report of emission capture
and detection signals — so parameters are tuned against measured attack
payoffs instead of intuition. It found a collusion cliff exactly at kappa and
a two-sided safe window for kappa (bloc < kappa <= 1 - bloc) that only exists
for blocs under 50%.

## Demo video script (~90 seconds)
- 0:00-0:15 Problem: "A subnet owner picks kappa, beta and scoring power
  blind. If a bloc crosses kappa, emission capture jumps off a cliff — and
  you find out after launch."
- 0:15-0:35 Run: `python3 -m subnet_stress.cli report --seed 42 --out reports`
  Show report.md: 45% bloc captures 0.25% for the worst miner, 50% jumps to
  23.2%, 60% takes the full 41% miner emission.
- 0:35-0:55 Attacks: Sybil x16 captures 32.7% under linear scoring, halved
  to 15.7% at scoring power 4; weight-copying earns ~101% of honest dividend
  but cosine-to-lagged-consensus 1.000 vs 0.989 honest flags it; at 75% lazy
  stake, lazy validators out-earn honest and top-10 quality capture falls
  61.8% -> 33.8%.
- 0:55-1:15 Sweep: `python3 -m subnet_stress.cli sweep --seed 42 --out reports`
  Kappa too low lets a 30% bloc capture 12.7%; kappa too high (0.7) hands a
  40% bloc the full 41% — minority veto. Raising beta rewards conformity
  (lazy/copier dividends up, honest down), not effort.
- 1:15-1:30 Close: "Offline, seeded, reproducible, 9 tests. Tune before you
  launch, not after emission is captured." Show tests passing.

## Submission checklist
- [ ] Public GitHub repo (aidieud) with README.md, RESULTS.md, code, tests
- [ ] Demo video recorded from script above, public link
- [ ] Pitch pasted into HackQuest, Developer Tools track
- [ ] State clearly: offline model of documented Yuma formulas, not chain code
