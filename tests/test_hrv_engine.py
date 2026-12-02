import unittest
import numpy as np
from src.hrv_engine.world import World
from src.hrv_engine.criteria import receptor


class Engine(unittest.TestCase):
    def test_empty_then_genesis(self):
        w=World(2)
        self.assertEqual(w.fluid(),list(range(24)))
        self.assertFalse(w.live())
        w.run(32)
        self.assertTrue(w.newborn)
        self.assertEqual(w.events[0]["kind"],"nucleation")
        self.assertLess(w.maxima["ledger"],1.e-13)

    def test_repeated_fusion_split_has_versioned_lineage_and_orthogonal_supports(self):
        w=World(4).run(32)
        roots=[n["id"] for n in w.live() if n["parent"]<0][:2]
        self.assertEqual(len(roots),2)
        w.dissolve(w.integrate(roots))
        c=w.integrate(roots)
        self.assertEqual(w.v[roots[0]]["parent"],c["id"])
        self.assertGreater(w.balances()[-1][1],0)
        q=w.projector(c["id"],"total")
        a=w.projector(roots[0],"total")
        np.testing.assert_allclose(q@a,a,atol=1.e-13)
        np.testing.assert_allclose(w.projector()+sum(w.projector(n["id"]) for n in w.live()),np.eye(len(q)),atol=1.e-13)
        for e in w.events:
            self.assertTrue(all(ver<e["seq"] for _,ver in e["inputs"]))
        self.assertLess(w.maxima["partition"],1.e-13)

    def test_receptor_requires_two_sources(self):
        rng=np.random.default_rng(7)
        data=[]
        for t in range(60):
            x=rng.normal(size=4)*[.1,1,.1,.1]
            data.append([t,0,x.tolist(),x[1]])
        r=receptor(data,[[1.,0,0,0]],1.,"full",rng)
        self.assertFalse(r["accepted"])
        self.assertFalse(r["criteria"][3])
        r=receptor(data,[[1.,0,0,0]],0.,"cov_only_U",rng)
        self.assertFalse(r["accepted"])

    def test_intervention_and_extended_frame_drift(self):
        w=World(0).run(176)
        self.assertLessEqual(max(w.maxima.values()),1.e-13)
        self.assertTrue(w.eti)
        for e in w.eti:
            self.assertEqual(e["criteria"]==[True]*4,e["accepted"])
            for prefix in ("clean","injured"):
                self.assertEqual(e["trajectories"][prefix+"_on"][0],e["trajectories"][prefix+"_off"][0])

