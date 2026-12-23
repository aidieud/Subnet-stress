# Subnet Stress — incentive-mechanism stress tester for Bittensor subnets

Developer tool (Bittensor Global Hackathon, Developer Tools track): simulate a
subnet's Yuma Consensus scoring under attack strategies *before* launch, and
emit a reproducible anti-gaming report. Subnet owners tune kappa/beta/scoring
power against measured emission capture instead of intuition.

## Run
```bash
python3 -m subnet_stress.cli report --seed 42 --out reports   # report.md + report.json
python3 -m subnet_stress.cli sweep  --seed 42 --out reports   # kappa/beta sweep
python3 -m unittest discover -s tests                          # 9 tests
```
Requires Python 3 + numpy. Fully offline; no wallet, no chain access.

## Architecture
- `subnet_stress/yuma.py` — documented Yuma math: stake-weighted kappa-median
  consensus, clipping, miner incentive, out-of-consensus bond penalty (beta),
  EMA bonds (alpha), validator dividends, 41/41/18 emission split.
- `subnet_stress/scenarios.py` — honest baseline + 4 attacks: validator-miner
  collusion (stake sweep), weight-copying (stale consensus replay), Sybil
  miners (identity splitting × scoring power), lazy validators (uniform weights).
- `subnet_stress/sweep.py` — kappa/beta parameter sweeps (capture vs distortion).
- `subnet_stress/cli.py` — seeded report/sweep generator (Markdown + JSON).
- Detection signals per scenario: emission capture %, clip rate, dividend
  ratio vs honest, cosine to lagged consensus, incentive Gini/HHI.

## Mapping to Bittensor docs (no fabricated APIs)
- Yuma Consensus, clipping, kappa=0.5 default, miner/validator emissions,
  bond penalty and EMA bonds: https://guides.learnbittensor.org/learn/yuma-consensus
- Emission split 41% miners / 41% validators+stakers / 18% owner, tempo/epoch:
  https://www.bittensor.com/docs/concepts/emissions
- Incentive mechanisms define how validators evaluate miners; weight matrices
  feed Yuma on-chain: https://guides.learnbittensor.org/learn/anatomy-of-incentive-mechanism
This is an offline model of the documented formulas, not Subtensor chain code
and not a claim about any live subnet. Weight-copying is modelled as replaying
the previous epoch's consensus (commit-reveal makes copied weights stale).

## Headline findings (seed 42, see RESULTS.md)
- Collusion cliff exactly at kappa: 45% bloc captures 0.25% of subnet emission
  for the worst miner; 50% captures 23.2%; 60% captures all 41%.
- Sybil splitting pays linearly under linear scoring (16 identities = 32.7%
  capture); winner-take-more scoring (power 4) halves it to 15.7%.
- Weight-copying earns ~101% of an honest validator's dividend when rankings
  are stable — but cosine-to-lagged-consensus = 1.000 vs 0.989 honest flags it.
- Lazy validators: at 75% lazy stake they out-earn honest validators per head
  and top-10 quality capture falls 61.8% -> 33.8%.

- Kappa has a two-sided safe window (sweep, seed 42): kappa=0.3 lets a 30%
  bloc capture 12.7% of emission; kappa=0.5 blocks blocs under 50%
  (45% -> 0.25%); but kappa above the honest stake share collapses honest
  consensus to the bloc's zero weights — kappa=0.7 hands a 40% bloc the
  full 41% miner emission (minority veto). Safe: bloc_share < kappa <=
  1 - bloc_share, which only exists for blocs under 50%.
- Beta rewards conformity, not effort (sweep): raising beta 0 -> 1 lifts
  lazy-validator dividend 0.0511 -> 0.0542 and copier ratio 1.003 -> 1.023,
  while honest dividend falls 0.0468 -> 0.0374 — honest noisy weights
  deviate from clipped consensus more than uniform/copied weights do.

## Roadmap to submission (deadline 22:59 19/1/2027 Asia/Saigon)
- Scoring-rule plug-ins, HTML report, import a subnet's real weight matrix
  from a CSV export for replay analysis.
- Registered solo on HackQuest 2026-12-21 (GitHub aidieud). Still needs
  Hoai: public GitHub repo access, demo video.
