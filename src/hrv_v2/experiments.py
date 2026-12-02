"""Paired ecological runs and off-policy interventions across 17 arms and 8 seeds."""
import argparse
from concurrent.futures import ProcessPoolExecutor
import copy
import json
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
    parser.add_argument("--out", default="results/v2/hrv_v2_ablations.json")
    parser.add_argument("--gate", default="results/v2/hrv_v2_resume_gate.json")
    args = parser.parse_args()
    gate = json.loads(Path(args.gate).read_text())
    if not (gate["whole"] == gate["resumed"] and gate["state_equal"] and gate["byte_equal"]):
        raise ValueError("resume equivalence evidence required before launching ablation matrix")
    seeds = list(range(8))
    banks = [common_bank(seed) for seed in seeds]
    work = [(seed, arm, banks[seed]) for seed in seeds for arm in ARMS]
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        runs = list(pool.map(single, work))
    write_json(
        args.out,
        dict(
            seeds=seeds,
            arms=ARMS,
            epochs=EPOCHS,
            budget=dsl.LIMITS,
            thresholds=dsl.THRESHOLDS,
            d_msg=D_MSG,
            d_max=5,
            bank=banks,
            gate=gate,
            python=platform.python_version(),
            numpy=np.__version__,
            runs=runs,
        ),
    )


if __name__ == "__main__":
    main()
