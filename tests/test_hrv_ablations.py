import unittest
from src.hrv_engine import programs as d
from src.hrv_engine.world import World,BURN
from src.hrv_engine.experiments import common_bank,offspring_response,transition


class Ablations(unittest.TestCase):
    def test_common_bootstrap_and_single_removal(self):
        a,b=World(1).run(BURN),World(1,"no_lateral_G").run(BURN)
        self.assertEqual(a.events,b.events)
        self.assertEqual(a.phi.tolist(),b.phi.tolist())
        b.advance()
        self.assertTrue(all(i>=0 and (b.v[i]["parent"]==j or b.v[j]["parent"]==i) for i,j,_ in b.edges))

    def test_frozen_program_charge_and_arity(self):
        p=d.make_probe(9,[.1,.3],.1)
        macros=[{"line":[0],"parts":["home","send"]}]
        random=d.randomized(macros,5)
        self.assertEqual(len(d.leaves(macros[0])),len(d.leaves(random[0])))
        self.assertEqual(d.search(p,macros,"joint"),d.search(p,macros,"joint"))
        for lib in ([],macros,random):
            r=d.search(p,lib,"joint")
            self.assertTrue(all(v<=d.LIMITS[k] for k,v in r["costs"].items()))
        self.assertFalse(d.cross_lineage(macros))
        self.assertTrue(d.cross_lineage([macros[0],{"line":[1],"parts":["home","bud"]}]))

    def test_dsl_causal_source_and_noisy_vote(self):
        p={"n":2,"source":1,"init":[0]*8,"noise":[3,0,0]}
        self.assertEqual(d.execute(p,["home","send"])[1],2)
        self.assertEqual(d.execute(p,["home","focus","repeat","vote"])[1],1)
        self.assertEqual(d.scores(d.execute(p,["bud"]),p,"fission")[0],.5)

    def test_counterfactual_birth_and_retention(self):
        bank=common_bank(3)
        for snap in bank["children"]:
            self.assertEqual(d.digest(bank["worlds"][snap["prebirth"]]),snap["prebirth"])
        base=offspring_response(bank,[],True)
        self.assertEqual(base,offspring_response(bank,[],True))
        success=dict(goal="relay",child_index=0,first={"word":["send"]})
        failure=dict(success,first=None)
        old=dict(caps=["relay"],cross=[],cells=[success])
        new=dict(caps=["joint"],cross=["joint"],cells=[failure])
        effect=transition(old,new,old,old)
        self.assertFalse(effect["qualified"])
        self.assertEqual(effect["instance_losses"],[[0,"relay"]])

