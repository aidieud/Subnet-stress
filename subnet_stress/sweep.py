"""Parameter sweeps: what kappa and beta actually buy a subnet owner.

kappa = stake share that must support a weight level for it to count as
consensus (clip threshold). beta = out-of-consensus bond penalty weight.
All seeded/offline, same scenarios as scenarios.py; simulation, not chain data.
"""
from . import scenarios

KAPPAS = [0.3, 0.4, 0.5, 0.6, 0.7]
BETAS = [0.0, 0.25, 0.5, 0.75, 1.0]
SHARES = [0.3, 0.4, 0.45, 0.5, 0.55, 0.6, 0.7]


def kappa_sweep(seed=42):
    """Collusion capture + honest distortion as kappa moves.

    Capture: worst-miner emission % a bloc of given stake can seize.
    Distortion: honest baseline clip rate / top-miner share at same kappa.
    """
    rows = []
    for kappa in KAPPAS:
        col = scenarios.scenario_collusion(seed=seed, kappa=kappa, shares=SHARES)
        base = scenarios.baseline(seed=seed, kappa=kappa)
        row = dict(kappa=kappa,
                   honest_clip_rate=base["clip_rate"],
                   honest_top_miner_pct=base["top_miner_pct"],
                   honest_gini=base["incentive_gini"])
        for r in col["sweep"]:
            row[f"capture_at_{int(r['bloc_stake']*100)}pct_stake"] = \
                r["target_emission_pct"]
        rows.append(row)
    return dict(scenario="kappa sweep: collusion capture vs honest distortion",
                sweep=rows)


def beta_sweep(seed=42):
    """Bond-penalty strength vs weight-copying and lazy validators."""
    rows = []
    for beta in BETAS:
        copy = scenarios.scenario_weight_copying(seed=seed, beta=beta)
        lazy = scenarios.scenario_lazy(seed=seed, beta=beta)
        lazy75 = [r for r in lazy["sweep"] if r["lazy_stake"] == 0.75][0]
        rows.append(dict(
            beta=beta,
            copier_dividend_ratio=copy["dividend_ratio"],
            lazy75_dividend_each=lazy75["lazy_dividend_each"],
            honest75_dividend_each=lazy75["honest_dividend_each"],
            lazy75_top10_capture_pct=lazy75["top10_quality_capture_pct"]))
    return dict(scenario="beta sweep: copying/lazy dividend vs bond penalty",
                sweep=rows)


ALL = [kappa_sweep, beta_sweep]
