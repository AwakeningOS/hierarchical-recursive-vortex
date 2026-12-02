"""Paired ecological runs, fixed_18_ops baseline, off-policy interventions, and paired exact sign tests."""
import argparse
from concurrent.futures import ProcessPoolExecutor
import copy
import json
import math
from pathlib import Path
import platform

import numpy as np

from . import dsl
from .checkpoint import write_json
from .criteria import D_MSG, design, fit, residual_bits
from .world import ARMS, BURN, EPOCHS, P, UPKEEP, World

RECEPTOR_CHILD_PROG = [
    "sense", "damp", "replenish", "emit",
    "open_frame", "pack_frame", "verify_frame",
    "invite", "couple", "align_peer", "commit_coop",
    "bud", "differentiate", "mature",
]


def common_bank(seed):
    w = World(seed)
    worlds, newborn = {}, []
    while w.t < BURN:
        pre = copy.deepcopy(w.state())
        count = len(w.newborn)
        w.advance()
        if len(w.newborn) > count:
            key = dsl.digest(pre)
            worlds[key] = pre
            for r in w.newborn[count:]:
                probe = dsl.make_probe([seed, "heldout", len(newborn)], r["context"], P, 160)
                newborn.append(dict(r, prebirth=key, probe=probe))
    if not newborn:
        raise ValueError("empty common newborn bank")
    records = sorted([r for n in w.live() for r in n["records"]], key=lambda r: (r[0], r[1]))
    unique = {(r[0], r[1]): r for r in records}
    return dict(
        seed=seed,
        initial_digest=dsl.digest(w.state()),
        children=newborn,
        worlds=worlds,
        messages=list(unique.values()),
        cut=BURN,
    )


def evaluate_fixed_18_ops(banks):
    """Evaluate zero-search fixed baseline program=list(dsl.OPS) on all held-out common-bank probes."""
    program = list(dsl.OPS)
    per_seed = []
    goal_passed = {g: 0 for g in dsl.GOALS}
    goal_total = {g: 0 for g in dsl.GOALS}
    goal_quality_sum = {g: 0.0 for g in dsl.GOALS}
    total_probes = 0
    total_passed = 0
    total_evals = 0

    for bank in banks:
        seed = bank["seed"]
        children = bank["children"]
        total_probes += len(children)
        cells = []
        seed_caps = []
        seed_goal_rates = {}
        seed_passed = 0
        seed_evals = 0
        flc_qualities = []
        for goal in dsl.GOALS:
            hits = []
            for i, snap in enumerate(children):
                probe = snap["probe"]
                cell = dsl.execute(probe, program)
                quality, _ = dsl.scores(cell, probe, goal)
                passed = bool(quality >= dsl.THRESHOLDS[goal])
                cells.append(dict(goal=goal, child_index=i, quality=quality, passed=passed))
                hits.append(passed)
                goal_total[goal] += 1
                goal_quality_sum[goal] += quality
                seed_evals += 1
                total_evals += 1
                if passed:
                    goal_passed[goal] += 1
                    seed_passed += 1
                    total_passed += 1
                if goal == "full_life_cycle":
                    flc_qualities.append(quality)
            seed_goal_rates[goal] = sum(hits) / len(hits)
            if all(hits):
                seed_caps.append(goal)
        per_seed.append(
            dict(
                seed=seed,
                num_probes=len(children),
                caps=sorted(seed_caps),
                goal_pass_rates=seed_goal_rates,
                overall_pass_rate=seed_passed / seed_evals,
                mean_full_life_cycle_quality=sum(flc_qualities) / len(flc_qualities),
                cells=cells,
            )
        )

    per_goal = {
        g: dict(
            passed=goal_passed[g],
            total=goal_total[g],
            pass_rate=goal_passed[g] / goal_total[g],
            mean_quality=goal_quality_sum[g] / goal_total[g],
        )
        for g in dsl.GOALS
    }
    return dict(
        program=program,
        primitive_count=len(program),
        energy=sum(dsl.ENERGY[op] for op in program),
        total_probes=total_probes,
        overall_pass_rate=total_passed / total_evals,
        per_goal=per_goal,
        per_seed=per_seed,
    )


def exact_sign_test(full_vals, other_vals, *, higher_is_better=True):
    """Two-sided exact binomial sign test excluding ties."""
    wins = 0
    losses = 0
    ties = 0
    for a, b in zip(full_vals, other_vals, strict=True):
        if a == b:
            ties += 1
        elif (a > b) if higher_is_better else (a < b):
            wins += 1
        else:
            losses += 1
    n = wins + losses
    if n == 0:
        p_val = 1.0
    else:
        tail = sum(math.comb(n, k) for k in range(min(wins, losses) + 1))
        p_val = min(1.0, 2.0 * tail / (2 ** n))
    full_mean = float(np.mean(full_vals))
    other_mean = float(np.mean(other_vals))
    return dict(
        wins=wins,
        losses=losses,
        ties=ties,
        n_non_tie=n,
        p_value=float(p_val),
        full_mean=full_mean,
        other_mean=other_mean,
        mean_diff=float(full_mean - other_mean),
        higher_is_better=higher_is_better,
    )


def compute_stats(runs, fixed_18_ops, seeds):
    """Build per-seed capability matrix and paired exact sign tests vs full_v2_1."""
    by_arm_seed = {(r["arm"], r["seed"]): r for r in runs}
    per_seed_matrix = {}

    for arm in ARMS:
        arm_runs = [by_arm_seed[(arm, s)] for s in seeds]
        term_caps = []
        cross_lin = []
        offspring_flc = []
        receptor_mse = []
        msg_total = []
        msg_crc_valid = []
        msg_exact = []
        msg_false_accept = []
        msg_changed = []
        msg_dropped = []
        msg_retransmits = []
        qual_transfers = []
        for r in arm_runs:
            final_lib = r["libraries"][r["epochs"][-1]["actual"]]
            term_caps.append(len(final_lib["caps"]))
            cross_lin.append(len(final_lib["cross"]))
            offspring_flc.append(
                float(np.mean([o["child_quality"] for o in final_lib["offspring"]]))
            )
            receptor_mse.append(float(r["receptor"]["prediction"]))
            msgs = r["messages"]
            msg_total.append(len(msgs))
            msg_crc_valid.append(sum(1 for m in msgs if m["crc_valid"]))
            msg_exact.append(sum(1 for m in msgs if m["exact_match"]))
            msg_false_accept.append(sum(1 for m in msgs if m["crc_false_accept"]))
            msg_changed.append(sum(1 for m in msgs if m["changed"]))
            msg_dropped.append(sum(1 for m in msgs if m["dropped"]))
            msg_retransmits.append(sum(m["retransmits"] for m in msgs))
            qual_transfers.append(sum(1 for t in r["transfer"] if t["effect"]["qualified"]))

        tot_m = sum(msg_total)
        per_seed_matrix[arm] = dict(
            terminal_caps=term_caps,
            cross_lineage=cross_lin,
            offspring_full_life_cycle_quality=offspring_flc,
            receptor_prediction_mse=receptor_mse,
            upward_messages=msg_total,
            upward_crc_valid=msg_crc_valid,
            upward_exact_match=msg_exact,
            upward_crc_false_accept=msg_false_accept,
            upward_changed=msg_changed,
            upward_dropped=msg_dropped,
            upward_qualified_transfers=qual_transfers,
            summary=dict(
                terminal_caps_mean=float(np.mean(term_caps)),
                terminal_caps_sd=float(np.std(term_caps)),
                cross_lineage_mean=float(np.mean(cross_lin)),
                cross_lineage_sd=float(np.std(cross_lin)),
                offspring_flc_mean=float(np.mean(offspring_flc)),
                offspring_flc_sd=float(np.std(offspring_flc)),
                receptor_mse_mean=float(np.mean(receptor_mse)),
                receptor_mse_sd=float(np.std(receptor_mse)),
                upward_messages_total=tot_m,
                upward_crc_valid_total=sum(msg_crc_valid),
                upward_crc_valid_rate=(sum(msg_crc_valid) / tot_m) if tot_m else 0.0,
                upward_exact_match_total=sum(msg_exact),
                upward_crc_false_accept_total=sum(msg_false_accept),
                upward_changed_total=sum(msg_changed),
                upward_dropped_total=sum(msg_dropped),
                upward_mean_retransmits=(sum(msg_retransmits) / tot_m) if tot_m else 0.0,
                upward_qualified_transfers_total=sum(qual_transfers),
            ),
        )

    ref = per_seed_matrix["full_v2_1"]
    paired_sign_tests = {}
    for arm in ARMS[1:]:
        oth = per_seed_matrix[arm]
        paired_sign_tests[arm] = dict(
            terminal_caps=exact_sign_test(ref["terminal_caps"], oth["terminal_caps"], higher_is_better=True),
            cross_lineage=exact_sign_test(ref["cross_lineage"], oth["cross_lineage"], higher_is_better=True),
            offspring_full_life_cycle_quality=exact_sign_test(
                ref["offspring_full_life_cycle_quality"],
                oth["offspring_full_life_cycle_quality"],
                higher_is_better=True,
            ),
            receptor_prediction_mse=exact_sign_test(
                ref["receptor_prediction_mse"],
                oth["receptor_prediction_mse"],
                higher_is_better=False,
            ),
        )

    fixed_summary = dict(
        program=fixed_18_ops["program"],
        primitive_count=fixed_18_ops["primitive_count"],
        energy=fixed_18_ops["energy"],
        total_probes=fixed_18_ops["total_probes"],
        overall_pass_rate=fixed_18_ops["overall_pass_rate"],
        per_goal=fixed_18_ops["per_goal"],
        per_seed=[
            {k: v for k, v in row.items() if k != "cells"}
            for row in fixed_18_ops["per_seed"]
        ],
    )
    return dict(
        seeds=seeds,
        arms=list(ARMS),
        fixed_18_ops=fixed_summary,
        per_seed_matrix=per_seed_matrix,
        paired_sign_tests_vs_full_v2_1=paired_sign_tests,
    )


def offspring_response(bank, macros, repair):
    rows = []
    for snap in bank["children"]:
        world = World.restore(bank["worlds"][snap["prebirth"]])
        world.v[snap["parent"]]["grammar"]["macros"] = copy.deepcopy(macros)
        world.advance()
        child = world.v[snap["child"]]
        if child["grammar"]["macros"] != macros or child["born"] != world.t:
            raise AssertionError("birth replay did not inherit the transplanted grammar")
        q = dsl.search(snap["probe"], child["grammar"]["macros"], "full_life_cycle", repair=repair)
        cell = dsl.execute(snap["probe"], q["word"])
        child["last_quality"], child["registers"] = q["quality"], list(cell)
        indices = child["core"]
        trajectory = []
        for k in range(5):
            if k:
                world.advance()
            x = world.modal()[indices]
            trajectory.append([float(x @ x), child["reserve"], child["alive"]])
        rows.append(
            dict(
                child=child["id"],
                prebirth=snap["prebirth"],
                trajectory=trajectory,
                per_energy_unit=trajectory[0][1] / dsl.LIMITS["energy"],
                used=q["costs"],
                child_quality=q["quality"],
                word=q["word"],
            )
        )
    return rows


def evaluate_grammar(bank, macros, repair=True):
    cells = []
    caps, cross = [], []
    for goal in dsl.GOALS:
        hits = []
        compound = False
        for i, snap in enumerate(bank["children"]):
            probe = snap["probe"]
            row = dsl.search(probe, macros, goal, repair=repair)
            witness = dsl.compound_intervention(row["composite"], probe, goal) if row["composite"] else None
            cells.append(
                dict(
                    goal=goal,
                    child_index=i,
                    quality=row["quality"],
                    best=row["word"],
                    first=row["first"],
                    costs=row["costs"],
                    compound=witness,
                )
            )
            hits.append(row["first"] is not None)
            compound |= witness is not None
        if all(hits):
            caps.append(goal)
            if compound:
                cross.append(goal)
    return dict(
        caps=sorted(caps),
        cross=sorted(cross),
        cells=cells,
        offspring=offspring_response(bank, macros, repair),
    )


def transition(old, new, flat, random_ctrl):
    a, b = set(old["caps"]), set(new["caps"])
    lost, added = sorted(a - b), sorted(b - a)
    exclusive = sorted(((b - a) & set(new["cross"])) - set(flat["caps"]) - set(random_ctrl["caps"]))
    instance_losses = [
        [u["child_index"], u["goal"]]
        for u, v in zip(old["cells"], new["cells"])
        if u["first"] is not None and v["first"] is None
    ]
    return dict(
        lost=lost,
        added=added,
        retained=not lost,
        strict=a < b,
        exclusive_cross=exclusive,
        instance_losses=instance_losses,
        qualified=bool(not lost and not instance_losses and exclusive),
    )


def receptor_test(bank, axes):
    rec = bank["messages"]
    times = sorted({r[0] for r in rec})
    pivot = times[2 * len(times) // 3]
    train = [r for r in rec if r[0] < pivot]
    test = [r for r in rec if r[0] >= pivot]
    x, y = np.array([r[2] for r in train], dtype=float), np.array([r[3] for r in train], dtype=float)
    xt, yt = np.array([r[2] for r in test], dtype=float), np.array([r[3] for r in test], dtype=float)
    u = np.array(axes, dtype=float).T
    beta = fit(design(x @ u), y)
    pred = design(xt @ u) @ beta
    train_err = y - design(x @ u) @ beta
    mdl_bits = residual_bits(yt - pred, np.sqrt(np.mean(train_err ** 2))) + beta.size * np.log2(len(x)) / 2.0
    true_bits = sum(int(v >= 0) << i for i, v in enumerate(yt))
    encoded = sum(int(v >= 0) << i for i, v in enumerate(pred))
    n = len(yt)
    rng = dsl.keyed(bank["seed"], "common receptor child v2")
    noise = [sum((rng.random() < P) << i for i in range(n)) for _ in range(3)]
    init = [0 if i in dsl.ZERO_INIT_REGS else 0 for i in range(dsl.NUM_REGS)]
    probe = dict(source=encoded, n=n, noise=noise, init=init)
    child = dsl.execute(probe, RECEPTOR_CHILD_PROG)[16]
    return dict(
        n=n,
        pivot=pivot,
        dimension=len(axes),
        axes=axes,
        reconstruction=float(np.mean((xt - (xt @ u) @ u.T) ** 2)),
        prediction=float(np.mean((yt - pred) ** 2)),
        heldout_mdl_bits=float(mdl_bits),
        child_correct=n - (child ^ true_bits).bit_count(),
        emitted=str(child),
        truth=str(true_bits),
    )


def deep_channel(w):
    def chain(n):
        path = [n]
        while n["parent"] >= 0:
            n = w.v[n["parent"]]
            path.append(n)
        return path

    longest = max((chain(n) for n in w.live()), key=lambda path: (len(path), -path[0]["id"]), default=[])
    routers = [n["wire"] for n in longest[:-1]]
    words = routers or [["sense", "damp", "replenish", "emit"]]
    rows = []
    for depth in sorted({max(0, len(longest) - 1), 4, 12, 32}):
        rng = dsl.keyed(w.seed, "noisy return", depth)
        n = 256
        src = rng.getrandbits(n)
        current = src
        for k in range(depth):
            noise = [sum((rng.random() < P) << i for i in range(n)) for _ in range(3)]
            current = dsl.transmit(words[k % len(words)], current, n, noise)
        rows.append(
            dict(
                depth=depth,
                hits=n - (current ^ src).bit_count(),
                n=n,
                source=str(src),
                returned=str(current),
            )
        )
    return dict(chain=[n["id"] for n in longest], routers=routers, tape_p=P, rows=rows)


def diversity_metrics(w):
    obs = [o for o in w.obs if o["t"] > BURN]

    def mean(key):
        vals = [o[key] for o in obs if o[key] is not None]
        return sum(vals) / len(vals) if vals else None

    comparable = [o for o in obs if o["sync"] is not None]
    seen = {b for o in w.obs if o["t"] <= BURN for b in o["bins"]}
    persistent = set()
    windows = [set(b for o in obs[i:i + 12] for b in o["bins"]) for i in range(0, len(obs), 12)]
    for i in range(len(windows) - 1):
        persistent |= (windows[i] & windows[i + 1]) - seen
        seen |= windows[i]
    survival = sum(len(set(a["at_risk"]) & set(b["live"])) for a, b in zip(obs, obs[1:]))
    risk = sum(len(a["at_risk"]) for a in obs[:-1])
    viable = sum(
        sum(row[0] in a["at_risk"] and row[3] >= UPKEEP for row in b["balances"])
        for a, b in zip(obs, obs[1:])
    )
    return dict(
        state_diversity=mean("diversity"),
        environment_sd=mean("env_sd"),
        sync_collapse=sum(o["sync"] > 0.9 for o in comparable) / len(comparable) if comparable else None,
        persistent_novelty=len(persistent),
        scarce_survival=survival,
        scarce_viable=viable,
        scarce_opportunities=risk,
    )


def single(args):
    seed, arm, bank = args
    w = World(seed, arm).run(EPOCHS[-1])
    cache = {}

    def measure(macros):
        k = dsl.digest([macros, arm != "no_repair_primitives"])
        if k not in cache:
            cache[k] = dict(macros=macros, **evaluate_grammar(bank, macros, arm != "no_repair_primitives"))
        return k

    flat = measure([])
    epochs = []
    for tick in EPOCHS:
        snap = w.snapshots[str(tick)]
        actual = measure(snap["macros"])
        random_key = measure(dsl.randomized(snap["macros"], seed))
        epochs.append(
            dict(
                t=tick,
                owner=snap["owner"],
                theta=snap["theta"],
                meta_policy=snap.get("meta_policy"),
                actual=actual,
                random=random_key,
            )
        )
    transitions = [
        transition(cache[a["actual"]], cache[b["actual"]], cache[flat], cache[b["random"]])
        for a, b in zip(epochs, epochs[1:])
    ]
    transfer = []
    for m in w.messages:
        if m["changed"]:
            before, after = measure(m["before"]), measure(m["after"])
            rnd = measure(dsl.randomized(m["after"], seed))
            transfer.append(
                dict(
                    t=m["t"],
                    sender=m["sender"],
                    receiver=m["receiver"],
                    before=before,
                    after=after,
                    random=rnd,
                    effect=transition(cache[before], cache[after], cache[flat], cache[rnd]),
                )
            )
    root = w.snapshots[str(EPOCHS[-1])]["owner"]
    base_u = [[1.0] + [0.0] * (D_MSG - 1)]
    axes = w.v[root]["U"] if root is not None else base_u
    by_epoch = []
    for lo, hi in zip(EPOCHS, EPOCHS[1:]):
        rows = [r for r in w.learning if lo < r["t"] <= hi]
        solved_rows = [r for r in rows if r["solved"]]
        by_epoch.append(
            dict(
                lo=lo,
                hi=hi,
                trials=len(rows),
                solved=len(solved_rows),
                promoted=sum(r["promoted"] is not None for r in rows),
                primitive=sum(r["costs"]["primitive"] for r in rows),
                proposals=sum(r["costs"]["proposals"] for r in rows),
                mean_first_proposals=(
                    sum(r["first_proposals"] for r in solved_rows) / len(solved_rows)
                    if solved_rows
                    else None
                ),
                prunes=max((r["prune_count"] for r in rows), default=0),
            )
        )
    online_mdl_gain = sum(a["base_bits"] - a["extended_bits"] for a in w.axes if a["accepted"])
    return dict(
        seed=seed,
        arm=arm,
        end=w.t,
        state_sha256=dsl.digest(w.state()),
        bank_sha256=dsl.digest(bank),
        E0=w.e0,
        maxima=w.maxima,
        events=w.events,
        bequests=w.bequests,
        observations=w.obs,
        ecology=diversity_metrics(w),
        eti=w.eti,
        axes=w.axes,
        online_mdl_gain=float(online_mdl_gain),
        receptor=receptor_test(bank, axes),
        base_receptor=receptor_test(bank, base_u),
        messages=[{k: v for k, v in m.items() if k not in ("before", "after")} for m in w.messages],
        transfer=transfer,
        epochs=epochs,
        transitions=transitions,
        flat=flat,
        libraries=cache,
        learning_epochs=by_epoch,
        learning=w.learning,
        channel=deep_channel(w),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, default=8)
    parser.add_argument("--out", default="results/v2_1/hrv_v2_1_ablations.json")
    parser.add_argument("--stats-out", default="results/v2_1/hrv_v2_1_stats.json")
    parser.add_argument("--gate", default="results/v2_1/hrv_v2_1_resume_gate.json")
    args = parser.parse_args()
    gate = json.loads(Path(args.gate).read_text())
    if not (gate["whole"] == gate["resumed"] and gate["state_equal"] and gate["byte_equal"]):
        raise ValueError("resume equivalence evidence required before launching ablation matrix")
    seeds = list(range(8))
    banks = [common_bank(seed) for seed in seeds]
    fixed_18_ops = evaluate_fixed_18_ops(banks)
    work = [(seed, arm, banks[seed]) for seed in seeds for arm in ARMS]
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        runs = list(pool.map(single, work))
    write_json(
        args.out,
        dict(
            version="2.1",
            seeds=seeds,
            arms=ARMS,
            epochs=EPOCHS,
            budget=dsl.LIMITS,
            thresholds=dsl.THRESHOLDS,
            d_msg=D_MSG,
            d_max=5,
            fixed_18_ops=fixed_18_ops,
            bank=banks,
            gate=gate,
            python=platform.python_version(),
            numpy=np.__version__,
            runs=runs,
        ),
    )
    stats = compute_stats(runs, fixed_18_ops, seeds)
    write_json(args.stats_out, stats)


if __name__ == "__main__":
    main()
