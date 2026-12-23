"""Yuma Consensus core, implemented from official Bittensor docs.

Source: https://guides.learnbittensor.org/learn/yuma-consensus
- Consensus weight Wbar_j = max weight level supported by >= kappa of stake.
- Clipped weight Wbar_ij = min(W_ij, Wbar_j), kappa default 0.5.
- Miner rank R_j = sum_i S_i * Wbar_ij; incentive M_j = R_j / sum R.
- Bond-weight Wtilde_ij = (1-beta) W_ij + beta Wbar_ij (out-of-consensus penalty).
- Instant bond dB_ij = S_i Wtilde_ij / sum_k S_k Wtilde_kj; EMA B = a dB + (1-a) B.
- Validator dividend share V_i = sum_j B_ij * M_j.
Emission split default: 41% miners / 41% validators+stakers / 18% owner
(https://www.bittensor.com/docs/concepts/emissions).
This is an offline model of the documented math, not chain code.
"""
import numpy as np

MINER_SHARE, VALIDATOR_SHARE, OWNER_SHARE = 0.41, 0.41, 0.18


def normalize_rows(W):
    W = np.clip(np.asarray(W, dtype=float), 0.0, None)
    s = W.sum(axis=1, keepdims=True)
    return np.divide(W, s, out=np.zeros_like(W), where=s > 0)


def consensus_weights(W, stake, kappa=0.5):
    """Stake-weighted kappa-median per miner column."""
    W = np.asarray(W, dtype=float)
    S = np.asarray(stake, dtype=float)
    S = S / S.sum()
    out = np.zeros(W.shape[1])
    for j in range(W.shape[1]):
        order = np.argsort(-W[:, j])          # most generous first
        cum = np.cumsum(S[order])
        # largest w with >= kappa stake at or above w: value where cum crosses kappa
        idx = int(np.searchsorted(cum, kappa - 1e-12))  # exact-boundary stake counts as supporting
        idx = min(idx, len(order) - 1)
        out[j] = W[order[idx], j]
    return out


def yuma_epoch(W, stake, bonds=None, kappa=0.5, beta=0.5, alpha=0.1):
    """One epoch. W: (validators x miners) rows normalized. Returns dict."""
    W = normalize_rows(W)
    S = np.asarray(stake, dtype=float); S = S / S.sum()
    cons = consensus_weights(W, S, kappa)
    clipped = np.minimum(W, cons)
    rank = S @ clipped
    incentive = rank / rank.sum() if rank.sum() > 0 else np.zeros_like(rank)
    bond_w = (1 - beta) * W + beta * clipped
    denom = (S[:, None] * bond_w).sum(axis=0, keepdims=True)
    instant = np.divide(S[:, None] * bond_w, denom,
                        out=np.zeros_like(bond_w), where=denom > 0)
    if bonds is None:
        bonds = instant.copy()
    else:
        bonds = alpha * instant + (1 - alpha) * np.asarray(bonds, dtype=float)
    dividends = bonds @ incentive
    if dividends.sum() > 0:
        dividends = dividends / dividends.sum()
    clip_rate = float((W - clipped).sum() / W.sum()) if W.sum() > 0 else 0.0
    return dict(consensus=cons, clipped=clipped, rank=rank, incentive=incentive,
                bonds=bonds, dividends=dividends, clip_rate=clip_rate,
                miner_emission=incentive * MINER_SHARE,
                validator_emission=dividends * VALIDATOR_SHARE)


def gini(x):
    x = np.sort(np.asarray(x, dtype=float))
    if x.sum() == 0:
        return 0.0
    n = len(x)
    return float((2 * np.arange(1, n + 1) @ x) / (n * x.sum()) - (n + 1) / n)


def hhi(x):
    x = np.asarray(x, dtype=float)
    return float(((x / x.sum()) ** 2).sum()) if x.sum() > 0 else 0.0
