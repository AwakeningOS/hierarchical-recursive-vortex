import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

from src.hrv_v2_1 import codec, dsl, meta
from src.hrv_v2_1.checkpoint import load, save, write_json
from src.hrv_v2_1.criteria import D_MAX, D_MSG, receptor
from src.hrv_v2_1.experiments import (
    common_bank,
    evaluate_fixed_18_ops,
    exact_sign_test,
    offspring_response,
    transition,
)
from src.hrv_v2_1.world import ARMS, BURN, MAX_RETRANSMITS, World


class HRV21Tests(unittest.TestCase):
    def test_codec_distinct_nesting_and_lineage_encodings(self):
        # Identical flattened leaves, different nesting structure
        t_flat = {"line": [0, 3], "parts": ["sense", "damp", "replenish", "emit"]}
        t_nested = {
            "line": [0, 3],
            "parts": [
                {"line": [0], "parts": ["sense", "damp", "replenish"]},
                "emit",
            ],
        }
        self.assertEqual(dsl.leaves(t_flat), dsl.leaves(t_nested))
        enc_flat = codec.serialize_macro(t_flat)
        enc_nested = codec.serialize_macro(t_nested)
        self.assertNotEqual(enc_flat, enc_nested)

        # Identical flattened leaves and structure, different lineage provenance
        t_line_a = {"line": [0, 3], "parts": ["sense", "damp", "replenish", "emit"]}
        t_line_b = {"line": [1, 4], "parts": ["sense", "damp", "replenish", "emit"]}
        self.assertEqual(dsl.leaves(t_line_a), dsl.leaves(t_line_b))
        self.assertNotEqual(codec.serialize_macro(t_line_a), codec.serialize_macro(t_line_b))

    def test_codec_round_trip_nested_cross_lineage_and_all_1bit_flips_rejected(self):
        nested_cross = {
            "line": [7],
            "parts": [
                {"line": [0, 2], "parts": ["sense", "damp", "replenish"]},
                {
                    "line": [1, 5],
                    "parts": [
                        {"line": [1], "parts": ["focus", "emit"]},
                        "mirror_b",
                        "mirror_c",
                        "vote",
                    ],
                },
                "open_frame",
                "pack_frame",
                "verify_frame",
            ],
        }
        self.assertTrue(dsl.cross_lineage([nested_cross]))
        tx_bits, width = codec.serialize_macro(nested_cross)
        rx_tree = codec.deserialize_macro(tx_bits, width)
        self.assertEqual(rx_tree, nested_cross)
        self.assertIsNot(rx_tree, nested_cross)

        # Every single 1-bit flip across payload AND CRC-16 must be rejected
        for bit_pos in range(width):
            corrupted = tx_bits ^ (1 << bit_pos)
            self.assertIsNone(
                codec.deserialize_macro(corrupted, width),
                f"1-bit flip at position {bit_pos}/{width} was not rejected by CRC-16",
            )

    def test_upward_transmission_receiver_only_no_oracle_and_retry_drop(self):
        # 1. Clean transmission: parent installs freshly reconstructed rx_tree with mdl_gain=0.0, origin_op="transfer"
        w = World(0, "noise_free_training").run(BURN)
        w.t = BURN + 3
        child = next(n for n in w.live() if n["parent"] >= 0)
        parent = w.v[child["parent"]]
        nested = {
            "line": child["line"],
            "parts": [
                {"line": [0], "parts": ["open_frame", "pack_frame"]},
                "verify_frame",
            ],
        }
        meta.add_macro(child["grammar"], nested, mdl_gain=9.5, origin_op="cross_lineage_splice", send_outbox=True)
        signals = w.physiology()
        w.ecology_learning(signals)
        sent = [m for m in w.messages if m["sender"] == child["id"]]
        self.assertTrue(sent)
        m = sent[-1]
        self.assertTrue(m["crc_valid"])
        self.assertTrue(m["exact_match"])
        self.assertFalse(m["crc_false_accept"])
        self.assertEqual(m["rx_tree"], nested)
        # Reconstruct strictly from rx_bits & width without touching tx_bits or tree
        self.assertEqual(codec.deserialize_macro(int(m["rx_bits"]), m["width"]), nested)
        key = meta.macro_key(nested)
        self.assertIn(key, parent["grammar"]["macro_stats"])
        self.assertEqual(parent["grammar"]["macro_stats"][key]["mdl"], 0.0)
        self.assertEqual(parent["grammar"]["macro_stats"][key]["origin_op"], "transfer")

        # 2. Persistent channel corruption: packet is dropped after MAX_RETRANSMITS attempts (no head-of-line lockup)
        w2 = World(0, "full_v2_1").run(BURN)
        child2 = next(n for n in w2.live() if n["parent"] >= 0)
        m1 = {"line": child2["line"], "parts": ["bud", "differentiate", "mature"]}
        m2 = {"line": child2["line"], "parts": ["invite", "couple"]}
        child2["grammar"]["outbox"] = [m1, m2]
        child2["grammar"]["outbox_head_retries"] = 0
        # Force a corrupted rx_bits by flipping bit 0 of transmit output
        orig_transmit = dsl.transmit
        with patch.object(dsl, "transmit", side_effect=lambda *a, **kw: orig_transmit(*a, **kw) ^ 1):
            for attempt in range(MAX_RETRANSMITS):
                w2.t = BURN + 3 * (attempt + 1)
                w2.ecology_learning({})
        c2_msgs = [m for m in w2.messages if m["sender"] == child2["id"]]
        self.assertEqual(len(c2_msgs), MAX_RETRANSMITS)
        self.assertTrue(all(not m["crc_valid"] for m in c2_msgs))
        self.assertEqual([m["retransmits"] for m in c2_msgs], list(range(MAX_RETRANSMITS)))
        self.assertFalse(c2_msgs[-2]["dropped"])
        self.assertTrue(c2_msgs[-1]["dropped"])
        # m1 was dropped, m2 is now head of outbox
        self.assertEqual(child2["grammar"]["outbox"], [m2])
        self.assertEqual(child2["grammar"]["outbox_head_retries"], 0)

    def test_fixed_18_ops_baseline_and_exact_sign_test(self):
        banks = [common_bank(0), common_bank(1)]
        fixed = evaluate_fixed_18_ops(banks)
        self.assertEqual(fixed["program"], list(dsl.OPS))
        self.assertEqual(fixed["primitive_count"], 18)
        self.assertGreaterEqual(fixed["overall_pass_rate"], 0.80)
        self.assertLessEqual(fixed["overall_pass_rate"], 1.0)
        self.assertEqual(fixed["per_goal"]["homeostasis"]["pass_rate"], 1.0)
        self.assertEqual(fixed["per_goal"]["morphogenesis"]["pass_rate"], 1.0)
        self.assertEqual(len(fixed["per_seed"]), 2)

        # Exact binomial sign tests
        s_8_0 = exact_sign_test([8] * 8, [4] * 8, higher_is_better=True)
        self.assertEqual((s_8_0["wins"], s_8_0["losses"], s_8_0["ties"]), (8, 0, 0))
        self.assertAlmostEqual(s_8_0["p_value"], 2.0 / 256.0, places=12)

        s_tie = exact_sign_test([8, 8, 8, 8], [8, 8, 8, 8], higher_is_better=True)
        self.assertEqual(s_tie["p_value"], 1.0)

        s_mse = exact_sign_test([0.01, 0.02, 0.01, 0.02], [0.05, 0.05, 0.05, 0.05], higher_is_better=False)
        self.assertEqual(s_mse["wins"], 4)
        self.assertAlmostEqual(s_mse["p_value"], 2.0 / 16.0, places=12)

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
        self.assertEqual(len(va["grammar"]["macros"]), 2)
        self.assertEqual(len(vb["grammar"]["macros"]), 2)
        self.assertTrue(any(b["kind"] == "eti_merge" for b in w.bequests))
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
        self.assertIsNone(dsl.search(probe, [], "full_life_cycle")["first"])
        self.assertIsNone(dsl.search(probe, rnd, "full_life_cycle")["first"])

    def test_16d_receptor_decoy_resistance_and_cross_child_gate(self):
        rng = np.random.default_rng(7)
        data_single = []
        for t in range(60):
            x = np.zeros(D_MSG)
            x[1] = rng.normal()
            data_single.append([t, 0, x.tolist(), float(x[1])])
        u0 = [[1.0] + [0.0] * (D_MSG - 1)]
        r_single = receptor(data_single, u0, 1.0, "full_v2_1", rng)
        self.assertIsNotNone(r_single)
        self.assertFalse(r_single["accepted"])
        self.assertFalse(r_single["criteria"][3])
        self.assertEqual(D_MSG, 16)
        self.assertEqual(D_MAX, 5)

    def test_common_bootstrap_across_all_17_arms(self):
        self.assertEqual(len(ARMS), 17)
        ref = World(1, "full_v2_1").run(BURN)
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
                cmd = [sys.executable, "-B", "-m", "src.hrv_v2_1", "--checkpoint", str(folder / name), *args]
                return subprocess.check_output(cmd, text=True).strip()

            ref = cli("whole", "--seed", "0", "--until", "140")
            cli("split", "--seed", "0", "--until", "95")
            middle = load(folder / "split")
            self.assertTrue(middle.learning and middle.eti and middle.bequests and middle.axes)
            got = cli("resumed", "--resume", str(folder / "split"), "--until", "140")
            self.assertEqual(ref, got)
            self.assertEqual((folder / "whole").read_bytes(), (folder / "resumed").read_bytes())
            self.assertEqual(load(folder / "whole").state(), load(folder / "resumed").state())
            if os.environ.get("HRV_V2_1_RESUME_EVIDENCE"):
                write_json(
                    os.environ["HRV_V2_1_RESUME_EVIDENCE"],
                    dict(
                        version="2.1",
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
                        intermediate_messages=len(middle.messages),
                    ),
                )

            path = folder / "current"
            w = World(23).run(4)
            save(w, path)
            old = path.read_bytes()
            with patch("src.hrv_v2_1.checkpoint.os.replace", side_effect=OSError("interrupted before rename")):
                with self.assertRaises(OSError):
                    save(w.run(5), path)
            self.assertEqual(path.read_bytes(), old)
            altered = json.loads(old)
            altered["state"]["pool"] += 1
            other = folder / "tampered"
            other.write_text(json.dumps(altered))
            with self.assertRaises(ValueError):
                load(other)
