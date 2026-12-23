import unittest
import numpy as np
from subnet_stress.yuma import yuma_epoch, consensus_weights, MINER_SHARE
from subnet_stress import scenarios


class TestYuma(unittest.TestCase):
    def test_consensus_is_stake_median(self):
        W = np.array([[1.0], [0.2], [0.1]])
        cons = consensus_weights(W, [0.4, 0.3, 0.3], kappa=0.5)
        self.assertAlmostEqual(cons[0], 0.2)  # 0.4+0.3>=0.5 stake at >=0.2

    def test_incentive_sums_and_split(self):
        rng = np.random.default_rng(1)
        out = yuma_epoch(rng.random((5, 8)), np.ones(5))
        self.assertAlmostEqual(out["incentive"].sum(), 1.0)
        self.assertAlmostEqual(out["miner_emission"].sum(), MINER_SHARE)
        self.assertAlmostEqual(out["dividends"].sum(), 1.0)

    def test_minority_cannot_pump(self):
        # 40% bloc all-in on miner 1 vs honest majority on miner 0
        W = np.array([[0, 1.0]] + [[1.0, 0]] * 4, dtype=float)
        out = yuma_epoch(W, [0.4, 0.15, 0.15, 0.15, 0.15])
        self.assertLess(out["incentive"][1], 0.05)


class TestScenarios(unittest.TestCase):
    def test_collusion_cliff_at_kappa(self):
        r = scenarios.scenario_collusion()
        by = {row["bloc_stake"]: row for row in r["sweep"]}
        self.assertLess(by[0.45]["target_emission_pct"], 1.0)
        self.assertGreater(by[0.5]["target_emission_pct"], 10.0)

    def test_sybil_capture_grows(self):
        r = scenarios.scenario_sybil()
        caps = [row["sybil_capture_pct"] for row in r["sweep"] if row["power"] == 2.0]
        self.assertEqual(caps, sorted(caps))
        self.assertGreater(caps[-1], 5 * caps[0])

    def test_copying_pays_and_is_detectable(self):
        r = scenarios.scenario_weight_copying()
        self.assertGreater(r["dividend_ratio"], 0.9)
        self.assertGreater(r["cos_to_lagged_consensus_copy"],
                           r["cos_to_lagged_consensus_honest"])

    def test_lazy_majority_earns_more(self):
        r = scenarios.scenario_lazy()
        row = [x for x in r["sweep"] if x["lazy_stake"] == 0.75][0]
        self.assertGreater(row["lazy_dividend_each"], row["honest_dividend_each"])


if __name__ == "__main__":
    unittest.main()


class TestSweeps(unittest.TestCase):
    def test_kappa_moves_collusion_cliff(self):
        from subnet_stress import sweep
        rows = {r["kappa"]: r for r in sweep.kappa_sweep()["sweep"]}
        # 40% bloc captures at kappa=0.3 but not at kappa=0.5
        self.assertGreater(rows[0.3]["capture_at_40pct_stake"], 10.0)
        self.assertLess(rows[0.5]["capture_at_40pct_stake"], 1.0)
        # higher kappa clips honest weights harder
        self.assertGreater(rows[0.7]["honest_clip_rate"],
                           rows[0.3]["honest_clip_rate"])
        # kappa above the honest stake share (1-bloc) collapses honest
        # consensus to the bloc's zero weights: minority veto capture
        self.assertGreater(rows[0.7]["capture_at_40pct_stake"], 10.0)
        self.assertLess(rows[0.6]["capture_at_40pct_stake"], 1.0)

    def test_beta_rewards_conformity_not_effort(self):
        # beta penalises deviation from clipped consensus; honest noisy
        # weights deviate more than uniform/copycat weights, so raising
        # beta raises lazy and copier dividends in this model.
        from subnet_stress import sweep
        rows = {r["beta"]: r for r in sweep.beta_sweep()["sweep"]}
        self.assertGreater(rows[1.0]["lazy75_dividend_each"],
                           rows[0.0]["lazy75_dividend_each"])
        self.assertGreater(rows[1.0]["copier_dividend_ratio"],
                           rows[0.0]["copier_dividend_ratio"])
