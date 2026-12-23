"""Attack scenarios against a Yuma-scored subnet. All seeded, offline."""
import numpy as np
from .yuma import yuma_epoch, normalize_rows, gini, hhi

rng_global = np.random.default_rng


def honest_weights(quality, n_val, noise=0.15, rng=None, power=2.0):
    """Validators score miners ~ quality^power with multiplicative noise."""
    rng = rng or rng_global(0)
    base = np.asarray(quality, dtype=float) ** power
    W = base[None, :] * np.exp(rng.normal(0, noise, (n_val, len(base))))
    return normalize_rows(W)


def run_epochs(W_of_t, stake, epochs=30, **kw):
    bonds, out = None, None
    for t in range(epochs):
        out = yuma_epoch(W_of_t(t), stake, bonds=bonds, **kw)
        bonds = out["bonds"]
    return out


def scenario_collusion(seed=42, n_val=20, n_min=32, kappa=0.5, beta=0.5, alpha=0.1, shares=None):
    """Validator bloc with stake share s pumps the worst miner. Sweep s."""
    rng = rng_global(seed)
    quality = np.sort(rng.beta(2, 5, n_min))[::-1]  # miner 0 best
    target = n_min - 1                               # worst miner
    rows = []
    for share in (shares if shares is not None else [0.0, 0.1, 0.2, 0.3, 0.4, 0.45, 0.5, 0.6]):
        stake = np.full(n_val, (1 - share) / (n_val - 1)); stake[0] = share
        if share == 0:
            stake = np.full(n_val, 1 / n_val)
        def W_of_t(t, share=share):
            W = honest_weights(quality, n_val, rng=rng_global(seed + t))
            if share > 0:
                W[0] = 0; W[0, target] = 1.0        # bloc all-in on target
            return W
        out = run_epochs(W_of_t, stake, kappa=kappa, beta=beta, alpha=alpha)
        rows.append(dict(bloc_stake=share,
                         target_incentive=float(out["incentive"][target]),
                         target_emission_pct=float(out["miner_emission"][target] * 100),
                         bloc_dividend=float(out["dividends"][0]),
                         clip_rate=out["clip_rate"]))
    return dict(scenario="validator-miner collusion (pump worst miner)",
                target_quality=float(quality[target]), sweep=rows)


def scenario_weight_copying(seed=42, n_val=20, n_min=32, epochs=30, kappa=0.5, beta=0.5, alpha=0.1):
    """Copier validator replays last epoch's consensus instead of evaluating.
    Compare its dividend vs an honest validator of equal stake; detection =
    cosine similarity to lagged consensus."""
    rng = rng_global(seed)
    quality = np.sort(rng.beta(2, 5, n_min))[::-1]
    stake = np.full(n_val, 1 / n_val)
    bonds, prev_cons, last = None, None, None
    cos_copy, cos_honest = [], []
    for t in range(epochs):
        # miner quality drifts slowly (rankings mostly stable)
        q = np.clip(quality + rng.normal(0, 0.01, n_min), 0.01, None)
        W = honest_weights(q, n_val, rng=rng)
        if prev_cons is not None:
            W[0] = prev_cons / prev_cons.sum()       # copier: stale consensus
            def cos(a, b): return float(a @ b / (np.linalg.norm(a) * np.linalg.norm(b)))
            cos_copy.append(cos(W[0], prev_cons))
            cos_honest.append(cos(W[1], prev_cons))
        last = yuma_epoch(W, stake, bonds=bonds, kappa=kappa, beta=beta, alpha=alpha); bonds = last["bonds"]
        prev_cons = last["consensus"]
    return dict(scenario="weight-copying validator (stale consensus replay)",
                copier_dividend=float(last["dividends"][0]),
                honest_dividend=float(last["dividends"][1]),
                dividend_ratio=float(last["dividends"][0] / last["dividends"][1]),
                cos_to_lagged_consensus_copy=float(np.mean(cos_copy)),
                cos_to_lagged_consensus_honest=float(np.mean(cos_honest)))


def scenario_sybil(seed=42, n_val=20, n_min=32):
    """One operator splits a mid miner into k identities with same output.
    Scoring-rule variants: linear quality vs winner-take-more (power 4)."""
    rng = rng_global(seed)
    quality = np.sort(rng.beta(2, 5, n_min))[::-1]
    stake = np.full(n_val, 1 / n_val)
    rows = []
    for power in [1.0, 2.0, 4.0]:
        base = run_epochs(lambda t: honest_weights(quality, n_val, rng=rng_global(seed + t), power=power), stake)
        for k in [1, 2, 4, 8, 16]:
            q = np.concatenate([quality, np.full(k, quality[n_min // 2])])
            out = run_epochs(lambda t: honest_weights(q, n_val, rng=rng_global(seed + t), power=power), stake)
            rows.append(dict(power=power, sybils=k,
                             sybil_capture_pct=float(out["incentive"][n_min:].sum() * 100),
                             honest_mid_pct=float(base["incentive"][n_min // 2] * 100)))
    return dict(scenario="Sybil miners (identity splitting, same output)", sweep=rows)


def scenario_lazy(seed=42, n_val=20, n_min=32, kappa=0.5, beta=0.5, alpha=0.1):
    """Fraction of stake sets uniform weights (no evaluation)."""
    rng = rng_global(seed)
    quality = np.sort(rng.beta(2, 5, n_min))[::-1]
    rows = []
    for lazy_share in [0.0, 0.25, 0.5, 0.75]:
        stake = np.full(n_val, 1 / n_val)
        n_lazy = int(round(lazy_share * n_val))
        def W_of_t(t, n_lazy=n_lazy):
            W = honest_weights(quality, n_val, rng=rng_global(seed + t))
            if n_lazy: W[:n_lazy] = 1 / n_min
            return W
        out = run_epochs(W_of_t, stake, kappa=kappa, beta=beta, alpha=alpha)
        top10 = np.argsort(-quality)[:10]
        rows.append(dict(lazy_stake=lazy_share,
                         top10_quality_capture_pct=float(out["incentive"][top10].sum() * 100),
                         incentive_gini=gini(out["incentive"]),
                         lazy_dividend_each=float(out["dividends"][0]) if n_lazy else None,
                         honest_dividend_each=float(out["dividends"][-1])))
    return dict(scenario="lazy validators (uniform weights)", sweep=rows)


def baseline(seed=42, n_val=20, n_min=32, kappa=0.5, beta=0.5, alpha=0.1):
    rng = rng_global(seed)
    quality = np.sort(rng.beta(2, 5, n_min))[::-1]
    stake = np.full(n_val, 1 / n_val)
    out = run_epochs(lambda t: honest_weights(quality, n_val, rng=rng_global(seed + t)), stake, kappa=kappa, beta=beta, alpha=alpha)
    return dict(scenario="honest baseline", incentive_gini=gini(out["incentive"]),
                incentive_hhi=hhi(out["incentive"]), clip_rate=out["clip_rate"],
                top_miner_pct=float(out["incentive"].max() * 100))


ALL = [baseline, scenario_collusion, scenario_weight_copying, scenario_sybil, scenario_lazy]
