import unittest
from analysis_19 import load_laps, format_lap

class TimingTests(unittest.TestCase):
    def test_classification(self):
        d = load_laps()
        self.assertEqual(d.lap.tolist(), list(range(1, 373)))
        self.assertAlmostEqual(d.iloc[-1].elapsed_s, 86644.363, places=3)
        self.assertEqual(int(d.loc[d.lap_s.idxmin(), "lap"]), 297)
        self.assertEqual(format_lap(d.lap_s.min()), "3:27.645")

    def test_sector_sums(self):
        d = load_laps()
        complete = d.dropna(subset=["sector1_s", "sector2_s", "sector3_s"])
        total = complete[["sector1_s", "sector2_s", "sector3_s"]].sum(axis=1)
        self.assertTrue(((total - complete.lap_s).abs() < .02).all())

    def test_slowest(self):
        d = load_laps()
        self.assertEqual(int(d.loc[d.slow_score.idxmax(), "lap"]), 275)
