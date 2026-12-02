"""Independent deterministic verifier for HRV v2 (replays all 136 trajectories, searches, knockouts, clamps, and 16D receptors)."""
import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import hashlib
import json
import math
from pathlib import Path
import random

import numpy as np

NAMES = (
    "sense", "damp", "replenish",
    "emit", "focus", "mirror_b", "mirror_c", "vote",
    "open_frame", "pack_frame", "verify_frame",
    "invite", "couple", "align_peer", "commit_coop",
    "bud", "differentiate", "mature",
)
REPAIR_OPS = {"focus", "mirror_b", "mirror_c", "vote"}
PRICES = {
    "sense": 1, "damp": 1, "replenish": 1,
    "emit": 1, "focus": 1, "mirror_b": 1, "mirror_c": 1, "vote": 1,
    "open_frame": 1, "pack_frame": 1, "verify_frame": 1,
    "invite": 1, "couple": 2, "align_peer": 1, "commit_coop": 2,
    "bud": 2, "differentiate": 2, "mature": 2,
}
TARGETS = {
    "homeostasis": (0,),
    "relay": (2,),
    "repair": (2,),
    "framing": (9,),
    "cooperation": (13,),
    "morphogenesis": (16,),
    "fault_tolerant_coop": (2, 9, 13),
    "full_life_cycle": (0, 2, 9, 13, 16),
}
ZERO_INIT = (6, 7, 8, 9, 10, 12, 13, 14)


def sha(x):
    return hashlib.sha256(
        json.dumps(x, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    ).hexdigest()


def require(ok, message):
    if not ok:
        raise ValueError(message)


def near(a, b):
    return math.isclose(a, b, rel_tol=2.0e-8, abs_tol=1.0e-11)


def flatten(expr):
    if isinstance(expr, str):
        return (expr,)
    return tuple(x for node in expr["parts"] for x in flatten(node))


def interpret(probe, program, cell=None):
    z = list(probe["init"] if cell is None else cell)
    n0, n1, n2 = probe["noise"]
    src = probe["source"]
    allbits = (1 << probe["n"]) - 1
    for op in program:
        if op == "sense":
            z[1] = src
        elif op == "damp":
            z[0] = z[0] & z[1]
        elif op == "replenish":
            z[0] = z[0] | z[1]
        elif op == "emit":
            z[2] = z[3] = z[0] ^ n0
        elif op == "focus":
            z[6] = allbits
        elif op == "mirror_b":
            z[4] = (z[4] & ~z[6]) | ((z[0] ^ n1) & z[6])
        elif op == "mirror_c":
            z[5] = (z[5] & ~z[6]) | ((z[0] ^ n2) & z[6])
        elif op == "vote":
            z[2] = (z[3] & z[4]) | (z[3] & z[5]) | (z[4] & z[5])
        elif op == "open_frame":
            z[7] = allbits
        elif op == "pack_frame":
            z[8] = z[2] & z[7]
        elif op == "verify_frame":
            z[9] = z[8] & ~(z[2] ^ z[8])
        elif op == "invite":
            z[10] = allbits
        elif op == "couple":
            z[11] = (z[11] & ~z[10]) | (z[2] & z[10])
        elif op == "align_peer":
            z[12] = z[10] & ~(z[11] ^ z[2])
        elif op == "commit_coop":
            z[13] = z[11] & z[12]
        elif op == "bud":
            z[14] = allbits & ~(z[0] ^ z[1])
        elif op == "differentiate":
            z[15] = (z[15] & ~z[14]) | (z[0] & z[14])
        elif op == "mature":
            z[16] = (z[16] & ~z[14]) | (z[15] & z[14] & ~(z[0] ^ z[15]))
        else:
            raise ValueError(op)
    return tuple(z)


def rating(probe, cell, goal):
    src, n = probe["source"], probe["n"]
    allbits = (1 << n) - 1
    match = [1.0 - (v ^ src).bit_count() / n for v in cell]
    quality = min(match[k] for k in TARGETS[goal])
    lanes = (match[3] + match[4] + match[5]) / 3.0
    g_focus = 0.08 if cell[6] == allbits else 0.0
    g_fhead = 0.08 if cell[7] == allbits else 0.0
    g_fbody = 0.08 * match[8] if cell[8] != 0 else 0.0
    g_cgate = 0.08 if cell[10] == allbits else 0.0
    g_peer = 0.10 * match[11]
    g_cack = 0.08 * (cell[12].bit_count() / n)
    g_mgate = 0.08 * (cell[14].bit_count() / n)
    g_bud = 0.10 * match[15]
    if goal == "homeostasis":
        guide = match[0] + 0.15 * match[1]
    elif goal == "relay":
        guide = match[0] + match[2] + 0.10 * match[1]
    elif goal == "repair":
        guide = match[0] + match[2] + 0.10 * match[1] + g_focus + 0.30 * lanes
    elif goal == "framing":
        guide = match[0] + match[2] + match[9] + 0.10 * match[1] + g_fhead + g_fbody
    elif goal == "cooperation":
        guide = (
            match[0] + match[2] + match[13]
            + 0.10 * match[1] + g_cgate + g_peer + g_cack
        )
    elif goal == "morphogenesis":
        guide = match[0] + match[16] + 0.10 * match[1] + g_mgate + g_bud
    elif goal == "fault_tolerant_coop":
        guide = (
            match[0] + match[2] + match[9] + match[13]
            + 0.10 * match[1] + g_focus + 0.30 * lanes + g_fhead + g_fbody + g_cgate + g_peer + g_cack
        )
    elif goal == "full_life_cycle":
        guide = (
            match[0] + match[2] + match[9] + match[13] + match[16]
            + 0.10 * match[1] + g_focus + 0.30 * lanes
            + g_fhead + g_fbody + g_cgate + g_peer + g_cack + g_mgate + g_bud
        )
    else:
        raise ValueError(goal)
    return quality, guide


def reference_search(probe, entries, goal, allow_repair, limits, threshold):
    tokens = [o for o in NAMES if allow_repair or o not in REPAIR_OPS] + entries
    random.Random(int(sha([probe["salt"], goal, "proposal ordering"])[:16], 16)).shuffle(tokens)
    tokens = [(e, flatten(e)) for e in tokens]
    start = tuple(probe["init"])
    frontier = [((), [], start)]
    budgets = {k: 0 for k in limits}
    visited_words = {()}
    visited_states = {start: 0}
    winner = rating(probe, start, goal)
    word = ()
    first = None
    for _ in range(10):
        candidates = []
        for prefix, expr, state in frontier:
            for token, ops in tokens:
                full = prefix + ops
                if full in visited_words:
                    continue
                visited_words.add(full)
                cost = dict(
                    primitive=len(ops),
                    steps=len(ops),
                    proposals=1,
                    energy=sum(PRICES[o] for o in ops),
                )
                used = {k: budgets[k] + cost[k] for k in limits}
                if any(used[k] > limits[k] for k in used):
                    continue
                budgets = used
                cell = interpret(probe, ops, state)
                score = rating(probe, cell, goal)
                tree = expr + [token]
                if score > winner or (score == winner and len(full) < len(word)):
                    word, winner = full, score
                if first is None and score[0] >= threshold:
                    first = dict(word=list(full), quality=score[0], parts=tree, costs=budgets.copy())
                prev_len = visited_states.get(cell)
                if prev_len is None or len(full) < prev_len:
                    visited_states[cell] = len(full)
                    candidates.append((full, tree, cell, score))
        if not candidates or budgets["proposals"] == limits["proposals"]:
            break
        candidates.sort(key=lambda c: (-c[3][0], -c[3][1], len(c[0])))
        chosen = []
        sigs = set()
        for c in candidates:
            st = c[2]
            sig = tuple(1 if st[idx] != start[idx] else 0 for idx in (0, 2, 6, 7, 9, 10, 12, 13, 14, 16))
            if sig not in sigs:
                chosen.append(c[:3])
                sigs.add(sig)
                if len(chosen) >= 3:
                    break
        for c in candidates:
            if len(chosen) >= 3:
                break
            if c[:3] not in chosen:
                chosen.append(c[:3])
        frontier = chosen
    return list(word), winner[0], first, budgets


def verified_lib(lib, bank, arm, limits, thresholds):
    hits = Counter()
    compound = set()
    children = bank["children"]
    require(len(lib["cells"]) == len(children) * len(TARGETS), "cell coverage")
    ids = set()
    for c in lib["cells"]:
        goal, i = c["goal"], c["child_index"]
        ids.add((goal, i))
        probe = children[i]["probe"]
        result = reference_search(probe, lib["macros"], goal, arm != "no_repair_primitives", limits, thresholds[goal])
        require(result == (c["best"], c["quality"], c["first"], c["costs"]), "independent search mismatch")
        if c["first"]:
            hits[goal] += 1
        w = c["compound"]
        if w:
            word = w["word"]
            require(rating(probe, interpret(probe, word), goal)[0] >= thresholds[goal], "compound endpoint")
            (a, b, l), (x, y, r) = w["spans"]
            require((b <= x or y <= a) and l[:len(r)] != r and r[:len(l)] != l, "distinct disjoint lineages")
            q = [rating(probe, interpret(probe, word[:i0] + word[j0:]), goal)[0] for i0, j0 in ((a, b), (x, y))]
            require(q == w["knockouts"] and max(q) < thresholds[goal], "knockout witness")
            compound.add(goal)
    caps = {g for g, n in hits.items() if n == len(children)}
    require(len(ids) == len(lib["cells"]) and set(lib["caps"]) == caps and set(lib["cross"]) == caps & compound, "capability sets")
    for b, snap in zip(lib["offspring"], children, strict=True):
        require(b["prebirth"] == snap["prebirth"] and b["child"] == snap["child"] and len(b["trajectory"]) == 5, "birth fork")
        require(near(b["per_energy_unit"] * limits["energy"], b["trajectory"][0][1]), "child energy scale")


def contrast(e, old, new, flat, rnd):
    a, b = set(old["caps"]), set(new["caps"])
    added, lost = b - a, a - b
    cross = added & set(new["cross"]) - set(flat["caps"]) - set(rnd["caps"])
    instance = [
        [x["child_index"], x["goal"]]
        for x, y in zip(old["cells"], new["cells"], strict=True)
        if x["first"] and not y["first"]
    ]
    expected = dict(
        lost=sorted(lost),
        added=sorted(added),
        strict=bool(added and not lost),
        retained=not lost,
        exclusive_cross=sorted(cross),
        instance_losses=instance,
        qualified=bool(cross and not lost and not instance),
    )
    require(e == expected, "set intervention")


def model_bits(x, y):
    cut = len(y) // 2
    X = np.column_stack([np.ones(len(y)), x])
    sol = np.linalg.lstsq(X[:cut], y[:cut], rcond=1.0e-8)[0]
    err = y - X @ sol
    sd = np.maximum(0.025, np.sqrt(np.mean(err[:cut] ** 2, axis=0)))
    return float(np.sum(np.log2(sd * np.sqrt(2 * math.pi) / 0.025) + (err[cut:] / sd) ** 2 / (2 * math.log(2)))) + sol.size * math.log2(cut) / 2


def check_pair(e, arm):
    s = np.array(e["series"])
    cov = np.cov(s.T)
    eff = float(np.trace(cov) ** 2 / np.trace(cov @ cov))
    coh = abs(cov[0, 1]) / np.sqrt(max(1.0e-30, cov[0, 0] * cov[1, 1]))
    sep = sum(model_bits(s[:-1, i], s[1:, i]) for i in range(2))
    union = model_bits(s[:-1], s[1:]) + sum(e["overhead"].values())
    require(
        all(near(a, e[k]) for a, k in [(eff, "d_eff"), (coh, "coherence"), (sep, "separate_bits"), (union, "integrated_bits"), (sep - union, "delta_L")]),
        "MDL or diversity",
    )
    r = e["trajectories"]
    qs = {}
    repair = {}
    ref = np.array(e["reference"])
    for key in ("on", "off"):
        m = np.array(r["clean_" + key])
        v = np.array(r["injured_" + key]) - m
        qs[key] = -np.mean(((m[1:] - ref) / np.maximum(0.005, ref)) ** 2)
        repair[key] = 1 - np.linalg.norm(v[-1]) / max(1.0e-12, np.linalg.norm(v[0]))
        require(near(qs[key], e["q_" + key]) and near(repair[key], e["repair_" + key]), "clamp or repair")
    require(all(r[s + "_on"][0] == r[s + "_off"][0] for s in ("clean", "injured")), "different clamp starts")
    flags = [eff > 1.12 and coh < 0.97, sep > union, qs["on"] - qs["off"] > 1.0e-5, repair["on"] > repair["off"]]
    accept = all(flags)
    if arm == "corr_only_fusion":
        accept = coh > 0.65
    if arm in ("top_down_only", "fixed_hierarchy"):
        accept = False
    require(flags == e["criteria"] and accept == e["accepted"], "ETI rule")


def verify_run(r, bank, bounds, th):
    arm = r["arm"]
    require(r["bank_sha256"] == sha(bank), "bank identity")
    require(max(r["maxima"].values()) <= 1.0e-13, "invariant tolerance")
    versions = {-1: 0}
    for i, e in enumerate(r["events"], 1):
        require(e["seq"] == i, "event sequence")
        for owner, ver in e["inputs"]:
            require(versions.pop(owner) == ver and ver < i, "consumed version")
        for owner, ver in e["outputs"]:
            require(ver == i and owner not in versions, "duplicate version")
            versions[owner] = ver
        if arm == "fixed_hierarchy":
            require(e["t"] <= 32, "fixed topology changed")
        if arm == "no_bequest" and e["kind"] in ("dissolution", "integration"):
            if e["kind"] == "dissolution":
                require(e.get("bequest_targets", []) == [], "no_bequest leaked dissolution bequest")
            else:
                require(e.get("merged_macros", 0) == 0, "no_bequest leaked ETI merge")
    if arm == "no_bequest":
        require(len(r["bequests"]) == 0, "no_bequest logged bequest")
    for row in r["observations"] + r["events"]:
        balances = row["balances"]
        total = math.fsum(sum(b[1:]) for b in balances)
        require(abs(total - r["E0"]) <= 1.0e-13 and min(min(b[1:]) for b in balances) >= 0, "negative reserve or norm error")
    for e in r["eti"]:
        check_pair(e, arm)
    for a in r["axes"]:
        require(len(a["axis"]) == 16 and a["before_dimension"] < 5, "16D receptor bounds")
        flags = [
            min(a["persistence"]) > 0.65,
            a["utility"] > 0.005,
            a["reserve"] >= 0.001,
            sum(v > 0 for v in a["cross_child"].values()) >= 2,
            a["base_bits"] > a["extended_bits"],
        ]
        accept = flags[2] if arm in ("cov_only_U", "random_axis_U") else all(flags) and arm != "fixed_U"
        require(flags == a["criteria"] and accept == a["accepted"], "receptor gate")
    for k in ("receptor", "base_receptor"):
        u = r[k]
        require(len(u["axes"]) <= 5 and len(u["axes"][0]) == 16, "receptor dimension cap")
        require(u["child_correct"] == u["n"] - (int(u["emitted"]) ^ int(u["truth"])).bit_count(), "receptor fitness")
    libs = r["libraries"]
    for key, lib in libs.items():
        require(sha([lib["macros"], arm != "no_repair_primitives"]) == key, "grammar identity")
        verified_lib(lib, bank, arm, bounds, th)
    for a, b, e in zip(r["epochs"], r["epochs"][1:], r["transitions"]):
        contrast(e, libs[a["actual"]], libs[b["actual"]], libs[r["flat"]], libs[b["random"]])
        require(
            [len(flatten(m)) for m in libs[b["actual"]]["macros"]]
            == [len(flatten(m)) for m in libs[b["random"]]["macros"]],
            "matched random arities",
        )
    for e in r["transfer"]:
        contrast(e["effect"], libs[e["before"]], libs[e["after"]], libs[r["flat"]], libs[e["random"]])
    require(len(r["transfer"]) == sum(m["changed"] for m in r["messages"]), "transfer event count")
    for row in r["channel"]["rows"]:
        rng = random.Random(int(sha([r["seed"], "noisy return", row["depth"]])[:16], 16))
        n = row["n"]
        src = rng.getrandbits(n)
        value = src
        routers = r["channel"]["routers"] or [["sense", "damp", "replenish", "emit"]]
        for i in range(row["depth"]):
            noise = [sum((rng.random() < 0.1) << j for j in range(n)) for _ in range(3)]
            init = [0 if idx in ZERO_INIT else 0 for idx in range(17)]
            value = interpret(dict(n=n, source=value, init=init, noise=noise), routers[i % len(routers)])[2]
        require((src, value, n - (src ^ value).bit_count()) == (int(row["source"]), int(row["returned"]), row["hits"]), "channel replay")


def verify_run_job(args):
    r, bank, bounds, th = args
    verify_run(r, bank, bounds, th)
    return True


def replay(job):
    from .world import World
    seed, arm, step = job
    return sha(World(seed, arm).run(step).state())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dir", type=Path, default=Path("results/v2"))
    parser.add_argument("--workers", type=int, default=8)
    args = parser.parse_args()

    def read(name):
        return json.loads((args.dir / name).read_bytes())

    data = read("hrv_v2_ablations.json")
    gate = read("hrv_v2_resume_gate.json")
    require(gate == data["gate"] and gate["whole"] == gate["resumed"] and gate["byte_equal"], "resume evidence")
    runs = data["runs"]
    require(
        len(data["seeds"]) >= 8
        and len(data["arms"]) == 17
        and len(runs) == len(data["seeds"]) * 17
        and {(r["seed"], r["arm"]) for r in runs} == {(s, a) for s in data["seeds"] for a in data["arms"]},
        "matrix coverage",
    )
    for bank in data["bank"]:
        require(all(sha(s) == key for key, s in bank["worlds"].items()), "prebirth world checksum")

    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        list(pool.map(verify_run_job, [(r, data["bank"][r["seed"]], data["budget"], data["thresholds"]) for r in runs]))
        for ref, got in zip(runs, pool.map(replay, [(r["seed"], r["arm"], r["end"]) for r in runs]), strict=True):
            require(ref["state_sha256"] == got, f"full-state replay {ref['seed']} {ref['arm']}")

    summary = dict(
        runs=len(runs),
        deterministic_state_replays=len(runs),
        prebirth_snapshots=sum(len(b["worlds"]) for b in data["bank"]),
        frozen_searches=sum(len(lib["cells"]) for r in runs for lib in r["libraries"].values()),
        intervals=sum(len(r["transitions"]) for r in runs),
        eti_clamps=sum(len(r["eti"]) for r in runs),
        receptor_decisions=sum(len(r["axes"]) for r in runs),
        bequests=sum(len(r["bequests"]) for r in runs),
        compound_knockouts=sum(
            1 for r in runs for lib in r["libraries"].values() for c in lib["cells"] if c["compound"] is not None
        ),
        ablations_sha256=hashlib.file_digest((args.dir / "hrv_v2_ablations.json").open("rb"), "sha256").hexdigest(),
        resume_gate_sha256=hashlib.file_digest((args.dir / "hrv_v2_resume_gate.json").open("rb"), "sha256").hexdigest(),
    )
    out = json.dumps(summary, sort_keys=True, indent=2) + "\n"
    (args.dir / "hrv_v2_verification.json").write_text(out)
    print(out, end="")


if __name__ == "__main__":
    main()
