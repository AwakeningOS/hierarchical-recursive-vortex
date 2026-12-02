import unittest
from fractions import Fraction as F
import mpmath as mp
from src.hrv_theory import verify,channel


class Theory(unittest.TestCase):
    def test_projectors_and_lineage(self):
        self.assertEqual(verify.projectors()["nested_rank"],4)
    def test_every_ledger(self):
        self.assertEqual(len({r["total"] for r in verify.ledger()}),1)
    def test_cantor(self):
        self.assertEqual(verify.supply()["finite_grid_unique"],8)
        for x,y in [(F(2,7),F(3,8)),(F(1,3),F(0))]:
            self.assertEqual(verify.cantor_read(verify.cantor_preimage(x,y)),(x,y))
    def test_locality(self):
        self.assertTrue(all(r["depth"]==r["first_difference"] for r in verify.causal_return()))
    def test_reconvergence_and_frontier(self):
        with mp.workdps(90):
            r=channel.run()
            self.assertGreater(F(r["collapsed_64"]),F(2,5))
            for c in r["certificates"]:
                self.assertLessEqual(mp.mpf(c["error_upper"]),mp.mpf(c["delta"]))
            with self.assertRaises(ValueError):
                channel.bundle_certificate(".2",20,".01")
    def test_genesis(self):
        with mp.workdps(90):
            r=verify.genesis()
            self.assertEqual(r["final_parents"]["v0"],"super")

