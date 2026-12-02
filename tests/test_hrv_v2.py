import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

from src.hrv_v2 import dsl, meta
from src.hrv_v2.checkpoint import load, save, write_json
from src.hrv_v2.criteria import D_MAX, D_MSG, receptor
from src.hrv_v2.experiments import common_bank, offspring_response, transition
from src.hrv_v2.world import ARMS, BURN, World


class HRV2Tests(unittest.TestCase):
    def test_empty_then_genesis_and_conservation(self):
        w = World(2)
        self.assertEqual(w.fluid(), list(range(24)))
        self.assertFalse(w.live())
        w.run(BURN)
        self.assertTrue(w.newborn)
        self.assertEqual(w.events[0]["kind"], "nucleation")
        self.assertLessEqual(max(w.maxima.values()), 1.0e-13)

    def test_repeated_fusion_split_and_orthogonal_supports(self):
        w = World(4).run(BURN)
        roots = [n["id"] for n in w.live() if n["parent"] < 0][:2]
        self.assertEqual(len(roots), 2)
        w.dissolve(w.integrate(roots))
        c = w.integrate(roots)
        self.assertEqual(w.v[roots[0]]["parent"], c["id"])
        q = w.projector(c["id"], "total")
        a = w.projector(roots[0], "total")
        np.testing.assert_allclose(q @ a, a, atol=1.0e-13)
        np.testing.assert_allclose(
            w.projector() + sum(w.projector(n["id"]) for n in w.live()),
            np.eye(len(q)),
            atol=1.0e-13,
        )
        for e in w.events:
            self.assertTrue(all(ver < e["seq"] for _, ver in e["inputs"]))
        self.assertLessEqual(max(w.maxima.values()), 1.0e-13)

    def test_dissolution_library_bequest_targets_and_no_bequest(self):
        # 1. Parent with surviving children -> bequeaths to surviving children
        w = World(0).run(BURN)
        parent = next(n for n in w.live() if any(c["parent"] == n["id"] for c in w.live()))
        kids = [c for c in w.live() if c["parent"] == parent["id"]]
        m_parent = {"line": parent["line"], "parts": ["sense", "damp", "replenish"]}
        meta.add_macro(parent["grammar"], m_parent, mdl_gain=5.0, send_outbox=False)
        w.t = BURN + 1
        w.dissolve(parent)
        for k in kids:
            self.assertTrue(any(dsl.leaves(m) == ("sense", "damp", "replenish") for m in k["grammar"]["macros"]))
            kept = next(m for m in k["grammar"]["macros"] if dsl.leaves(m) == ("sense", "damp", "replenish"))
            self.assertEqual(kept["line"], parent["line"])

        # 2. Childless child -> bequeaths to parent (blocked in no_upward_macro)
        w2 = World(0).run(BURN)
        child = next(n for n in w2.live() if n["parent"] >= 0)
        p2 = w2.v[child["parent"]]
        m_child = {"line": child["line"], "parts": ["open_frame", "pack_frame", "verify_frame"]}
        meta.add_macro(child["grammar"], m_child, mdl_gain=4.0, send_outbox=False)
        w2.t = BURN + 1
        w2.dissolve(child)
        self.assertTrue(any(dsl.leaves(m) == ("open_frame", "pack_frame", "verify_frame") for m in p2["grammar"]["macros"]))

        w2_nou = World(0, "no_upward_macro").run(BURN)
        child_nou = next(n for n in w2_nou.live() if n["parent"] >= 0)
        p2_nou = w2_nou.v[child_nou["parent"]]
        meta.add_macro(child_nou["grammar"], {"line": child_nou["line"], "parts": ["open_frame", "pack_frame", "verify_frame"]}, mdl_gain=4.0, send_outbox=False)
        w2_nou.t = BURN + 1
        w2_nou.dissolve(child_nou)
        self.assertFalse(any(dsl.leaves(m) == ("open_frame", "pack_frame", "verify_frame") for m in p2_nou["grammar"]["macros"]))

        # 3. Top-level childless vortex -> bequeaths to strongest G_t-coupled neighbor
        w3 = World(1).run(BURN)
        w3.t = BURN + 1
        w3.graph()
        top_roots = [n for n in w3.live() if n["parent"] < 0]
        # Dissolve children of first root so it becomes top-level and childless
        target_root = top_roots[0]
        for k in [c for c in w3.live() if c["parent"] == target_root["id"]]:
            w3.dissolve(k)
        w3.graph()
        m_nbr = {"line": target_root["line"], "parts": ["bud", "differentiate", "mature"]}
        meta.add_macro(target_root["grammar"], m_nbr, mdl_gain=6.0, send_outbox=False)
        w3.dissolve(target_root)
        ev = w3.events[-1]
        self.assertEqual(len(ev["bequest_targets"]), 1)
        nbr_id = ev["bequest_targets"][0]
        self.assertTrue(any(dsl.leaves(m) == ("bud", "differentiate", "mature") for m in w3.v[nbr_id]["grammar"]["macros"]))

        # 4. no_bequest -> zero cultural bequest on dissolution and ETI
        w4 = World(0, "no_bequest").run(BURN)
        w4.t = BURN + 1
        p4 = next(n for n in w4.live() if any(c["parent"] == n["id"] for c in w4.live()))
        k4 = [c for c in w4.live() if c["parent"] == p4["id"]]
        meta.add_macro(p4["grammar"], {"line": p4["line"], "parts": ["sense", "damp", "replenish"]}, mdl_gain=5.0, send_outbox=False)
        w4.dissolve(p4)
        self.assertEqual(len(w4.bequests), 0)
        for c in k4:
            self.assertEqual(c["grammar"]["macros"], [])
        self.assertLessEqual(max(w.maxima.values()), 1.0e-13)

    def test_eti_coalition_library_merge_and_share(self):
        w = World(4).run(BURN)
        w.t = BURN + 1
        roots = [n["id"] for n in w.live() if n["parent"] < 0][:2]
        va, vb = w.v[roots[0]], w.v[roots[1]]
        ma = {"line": va["line"], "parts": ["sense", "damp", "replenish"]}
        mb = {"line": vb["line"], "parts": ["open_frame", "pack_frame", "verify_frame"]}
        meta.add_macro(va["grammar"], ma, mdl_gain=5.0, send_outbox=False)
        meta.add_macro(vb["grammar"], mb, mdl_gain=5.0, send_outbox=False)
        c = w.integrate(roots)
        c_lines = [tuple(m["line"]) for m in c["grammar"]["macros"]]
        self.assertIn(tuple(va["line"]), c_lines)
        self.assertIn(tuple(vb["line"]), c_lines)
        # Shared back to coordinated members
        self.assertEqual(len(va["grammar"]["macros"]), 2)
        self.assertEqual(len(vb["grammar"]["macros"]), 2)
        self.assertTrue(any(b["kind"] == "eti_merge" for b in w.bequests))
        # Epoch snapshot tracks the ETI super-vortex containing the founding root subtree
        w.t = 80
        w.epoch()
        self.assertEqual(w.snapshots["80"]["owner"], c["id"])
        self.assertLessEqual(max(w.maxima.values()), 1.0e-13)

    def test_18_op_dsl_budget_and_cross_lineage_knockout(self):
        self.assertEqual(len(dsl.OPS), 18)
        self.assertEqual(len(dsl.GOALS), 8)
        probe = dsl.make_probe(11, [0.1, -0.2, 0.3, 0.0], p=0.10, pairs=160)
        m_home = {"line": [0], "parts": ["sense", "damp", "replenish"]}
        m_rep = {"line": [1], "parts": ["focus", "emit", "mirror_b", "mirror_c", "vote"]}
        m_frm = {"line": [2], "parts": ["open_frame", "pack_frame", "verify_frame"]}
        m_coop = {"line": [3], "parts": ["invite", "couple", "align_peer", "commit_coop"]}
        m_morph = {"line": [4], "parts": ["bud", "differentiate", "mature"]}
        macros = [m_home, m_rep, m_frm, m_coop, m_morph]
        rnd = dsl.randomized(macros, 9)
        self.assertEqual([len(dsl.leaves(m)) for m in macros], [len(dsl.leaves(m)) for m in rnd])

        res_full = dsl.search(probe, macros, "full_life_cycle")
        self.assertIsNotNone(res_full["first"])
        self.assertTrue(all(v <= dsl.LIMITS[k] for k, v in res_full["costs"].items()))
        # Every macro invocation charges constituent primitives & energy
        first_word = res_full["first"]["word"]
        self.assertGreaterEqual(res_full["first"]["costs"]["primitive"], len(first_word))
        self.assertGreaterEqual(
            res_full["first"]["costs"]["energy"],
            sum(dsl.ENERGY[op] for op in first_word),
        )
        self.assertIsNotNone(res_full["composite"])
        witness = dsl.compound_intervention(res_full["composite"], probe, "full_life_cycle")
        self.assertIsNotNone(witness)
        self.assertLess(max(witness["knockouts"]), dsl.THRESHOLDS["full_life_cycle"])

        # Flat primitives and arity-matched random macros fail deep compound skill
        self.assertIsNone(dsl.search(probe, [], "full_life_cycle")["first"])
        self.assertIsNone(dsl.search(probe, rnd, "full_life_cycle")["first"])

    def test_stitch_corpus_refactoring_and_mdl_gain(self):
        g = meta.new_grammar()
        raw_trace = ["sense", "damp", "replenish", "open_frame", "pack_frame", "verify_frame"]
        g["corpus"] = [list(raw_trace) for _ in range(3)]
        m_home = {"line": [0], "parts": ["sense", "damp", "replenish"]}
        gain_home, occ_home = meta.corpus_mdl_gain(g["corpus"], ["sense", "damp", "replenish"], len(g["macros"]))
        self.assertGreater(gain_home, 0.0)
        self.assertEqual(occ_home, 3)
        meta.add_macro(g, m_home, mdl_gain=gain_home, send_outbox=False)
        meta._refactor_corpus(g)
        self.assertEqual(g["corpus"][0][0], m_home)
        cands = meta._stitch_candidates(
            g["corpus"], [0], len(g["macros"]), {"goal_bridge_abstract", "trigram_compress"}
        )
        self.assertTrue(any(c[0] == "goal_bridge_abstract" and dsl.leaves(c[3]) == ("open_frame", "pack_frame", "verify_frame") for c in cands))
        # Singleton pattern must not yield positive MDL gain
        neg_gain, _ = meta.corpus_mdl_gain(g["corpus"], ["bud", "differentiate"], len(g["macros"]))
        self.assertLess(neg_gain, 0.0)

    def test_16d_receptor_decoy_resistance_and_cross_child_gate(self):
        rng = np.random.default_rng(7)
        # Single-child causal signal along axis 1 must be rejected by cross-child criterion
        data_single = []
        for t in range(60):
            x = np.zeros(D_MSG)
            x[1] = rng.normal()
            data_single.append([t, 0, x.tolist(), float(x[1])])
        u0 = [[1.0] + [0.0] * (D_MSG - 1)]
        r_single = receptor(data_single, u0, 1.0, "full_v2", rng)
        self.assertIsNotNone(r_single)
        self.assertFalse(r_single["accepted"])
        self.assertFalse(r_single["criteria"][3])

        # Multi-child 4 causal modes + 12 high-variance oscillatory nuisance modes
        q_mix, r_mix = np.linalg.qr(rng.normal(size=(D_MSG, D_MSG)))
        q_mix = q_mix * np.where(np.diag(r_mix) < 0.0, -1.0, 1.0)
        data_decoy = []
        for t in range(48):
            for child in range(3):
                causal = 0.15 * rng.normal(size=4)
                nuis = np.array([0.65 * np.sin(0.8 * t + k + 2 * child) + 0.05 * rng.normal() for k in range(12)])
                msg = (q_mix @ np.concatenate((causal, nuis))).tolist()
                target = float(causal[0] + 0.5 * causal[1] + 0.4 * causal[2])
                data_decoy.append([t, child, msg, target])
        r_cov = receptor(data_decoy, u0, 1.0, "cov_only_U", rng)
        r_full = receptor(data_decoy, u0, 1.0, "full_v2", rng)
        self.assertTrue(r_cov["accepted"])
        self.assertFalse(all(r_cov["criteria"]))  # Nuisance fails causal/MDL criteria
        self.assertTrue(r_full["accepted"])
        self.assertGreater(r_full["utility"], r_cov["utility"])
        self.assertGreater(r_full["base_bits"] - r_full["extended_bits"], 0.0)
        self.assertLess(r_cov["base_bits"] - r_cov["extended_bits"], 0.0)
        self.assertEqual(D_MSG, 16)
        self.assertEqual(D_MAX, 5)

    def test_structural_meta_rule_delayed_credit_and_prune(self):
        g = meta.new_grammar()
        m_used = {"line": [0], "parts": ["sense", "damp", "replenish"]}
        m_dead = {"line": [0], "parts": ["open_frame", "pack_frame"]}
        meta.add_macro(g, m_used, mdl_gain=2.0, origin_op="trigram_compress", send_outbox=False)
        meta.add_macro(g, m_dead, mdl_gain=1.0, origin_op="bigram_compress", send_outbox=False)
        g["meta_policy"]["pending_credits"].extend([
            {"key": meta.macro_key(m_used), "op": "trigram_compress", "born": 36, "baseline_props": 200, "trials_left": 2, "hits": 0, "reward_sum": 0.0},
            {"key": meta.macro_key(m_dead), "op": "bigram_compress", "born": 36, "baseline_props": 200, "trials_left": 2, "hits": 0, "reward_sum": 0.0},
        ])
        solved_used = {"parts": [m_used], "costs": {"proposals": 40}}
        meta._update_delayed_credit(g, solved_used)
        meta._update_delayed_credit(g, solved_used)
        self.assertGreater(g["meta_policy"]["weights"]["trigram_compress"], 0.0)
        self.assertLess(g["meta_policy"]["weights"]["bigram_compress"], 0.0)

    def test_common_bootstrap_across_all_17_arms(self):
        self.assertEqual(len(ARMS), 17)
        ref = World(1, "full_v2").run(BURN)
        for arm in ARMS[1:]:
            other = World(1, arm).run(BURN)
            self.assertEqual(ref.events, other.events, f"bootstrap diverged for {arm}")
            self.assertEqual(ref.phi.tolist(), other.phi.tolist(), f"phi diverged for {arm}")

        bank = common_bank(3)
        for snap in bank["children"]:
            self.assertEqual(dsl.digest(bank["worlds"][snap["prebirth"]]), snap["prebirth"])
        base = offspring_response(bank, [], True)
        self.assertEqual(base, offspring_response(bank, [], True))
        success = dict(goal="relay", child_index=0, first={"word": ["sense", "damp", "replenish", "emit"]})
        failure = dict(success, first=None)
        old = dict(caps=["relay"], cross=[], cells=[success])
        new = dict(caps=["full_life_cycle"], cross=["full_life_cycle"], cells=[failure])
        effect = transition(old, new, old, old)
        self.assertFalse(effect["qualified"])
        self.assertEqual(effect["instance_losses"], [[0, "relay"]])

    def test_cli_resume_equivalence_and_tamper_rejection(self):
        base = Path("checkpoints/tests")
        base.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=base) as tmpdir:
            folder = Path(tmpdir)

            def cli(name, *args):
                cmd = [sys.executable, "-B", "-m", "src.hrv_v2", "--checkpoint", str(folder / name), *args]
                return subprocess.check_output(cmd, text=True).strip()

            ref = cli("whole", "--seed", "0", "--until", "140")
            cli("split", "--seed", "0", "--until", "95")
            middle = load(folder / "split")
            self.assertTrue(middle.learning and middle.eti and middle.bequests and middle.axes)
            got = cli("resumed", "--resume", str(folder / "split"), "--until", "140")
            self.assertEqual(ref, got)
            self.assertEqual((folder / "whole").read_bytes(), (folder / "resumed").read_bytes())
            self.assertEqual(load(folder / "whole").state(), load(folder / "resumed").state())
            if os.environ.get("HRV_V2_RESUME_EVIDENCE"):
                write_json(
                    os.environ["HRV_V2_RESUME_EVIDENCE"],
                    dict(
                        seed=0,
                        cut=95,
                        end=140,
                        whole=ref,
                        resumed=got,
                        byte_equal=True,
                        state_equal=True,
                        intermediate_events=len(middle.events),
                        intermediate_eti=len(middle.eti),
                        intermediate_bequests=len(middle.bequests),
                        intermediate_axes=len(middle.axes),
                        intermediate_learning=len(middle.learning),
                    ),
                )

            path = folder / "current"
            w = World(23).run(4)
            save(w, path)
            old = path.read_bytes()
            with patch("src.hrv_v2.checkpoint.os.replace", side_effect=OSError("interrupted before rename")):
                with self.assertRaises(OSError):
                    save(w.run(5), path)
            self.assertEqual(path.read_bytes(), old)
            altered = json.loads(old)
            altered["state"]["pool"] += 1
            other = folder / "tampered"
            other.write_text(json.dumps(altered))
            with self.assertRaises(ValueError):
                load(other)
