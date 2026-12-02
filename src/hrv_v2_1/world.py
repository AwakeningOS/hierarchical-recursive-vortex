"""Finite, closed hybrid universe for HRV v2.1 with oracle-free CRC-16 upward transmission."""
import copy
import math
import numpy as np

from . import codec, dsl, meta
from .criteria import (
    AXIS_COST,
    CAUSAL_MIN,
    COHERENCE_MAX,
    D_MAX,
    D_MIN,
    D_MSG,
    pair_statistics,
    receptor,
)

BURN = 32
EPOCHS = (BURN, 80, 128, 176, 224)
ARMS = (
    "full_v2_1",
    "no_bequest",
    "no_lateral_G",
    "unregulated_sync",
    "fixed_hierarchy",
    "top_down_only",
    "corr_only_fusion",
    "no_upward_macro",
    "random_macro",
    "fixed_U",
    "cov_only_U",
    "random_axis_U",
    "no_repair_primitives",
    "noise_free_training",
    "flat_primitives_only",
    "fixed_meta_E",
    "scalar_meta_E",
)
UPKEEP = 0.00065
P = 0.10
MAX_RETRANSMITS = 4

_NUIS_OMEGA = np.array([0.67 + 0.31 * k for k in range(D_MSG - 4)], dtype=float)
_NUIS_AMPS = np.array([0.45 + 0.03 * k for k in range(D_MSG - 4)], dtype=float)
_NUIS_PHASES = np.array([0.41 * k for k in range(D_MSG - 4)], dtype=float)


def rotate_columns(q, i, j, angle):
    """Exact Cayley column rotation preserving Q^T Q = I."""
    h = math.tan(angle / 2)
    c, s = (1 - h * h) / (1 + h * h), 2 * h / (1 + h * h)
    u, v = q[:, i].copy(), q[:, j].copy()
    q[:, i], q[:, j] = c * u + s * v, c * v - s * u


def pair_turn(x, i, j, angle):
    c, s = math.cos(angle), math.sin(angle)
    a, b = x[i], x[j]
    x[i], x[j] = c * a - s * b, s * a + c * b


class World:
    def __init__(self, seed=0, arm="full_v2_1"):
        if arm not in ARMS:
            raise ValueError(arm)
        self.seed, self.arm, self.t = int(seed), arm, 0
        self.rng = np.random.default_rng(self.seed)
        self.frame = np.eye(24)
        self.phi = np.zeros(24)
        self.freq = self.rng.uniform(0.12, 0.42, 4).tolist()
        self.drive = [0.0] * 4
        masses = 0.56 * self.rng.dirichlet(np.full(4, 12.0))
        for patch, mass in enumerate(masses):
            i = 6 * patch
            phase, phase2 = self.rng.uniform(-np.pi, np.pi, 2)
            frac = self.rng.uniform(0.10, 0.30)
            self.phi[i:i + 6] = np.sqrt(mass) * np.array([
                np.sqrt(0.7 * frac) * np.cos(phase),
                np.sqrt(0.7 * frac) * np.sin(phase),
                np.sqrt(0.7 * (1 - frac)),
                np.sqrt(0.28) * np.cos(phase2),
                np.sqrt(0.28) * np.sin(phase2),
                np.sqrt(0.02),
            ])
        self.pool = 0.44
        self.e0 = float(self.phi @ self.phi) + self.pool

        # Fixed 16x16 orthogonal mixing matrix per universe seed for 16D messages
        mix_rng = np.random.default_rng([self.seed, 1601])
        q_mix, r_mix = np.linalg.qr(mix_rng.normal(size=(D_MSG, D_MSG)))
        self.msg_mix = q_mix * np.where(np.diag(r_mix) < 0.0, -1.0, 1.0)

        self.v = []
        self.edges, self.events = [], []
        self.fluid_version = 0
        self.dwell = [0] * 4
        self.prev_xy = [None] * 4
        self.eti, self.axes, self.messages, self.learning, self.obs, self.newborn = [], [], [], [], [], []
        self.bequests = []
        self.maxima = dict(ledger=0.0, physical=0.0, partition=0.0, frame=0.0)
        self.snapshots = {}

    def state(self):
        s = {k: v for k, v in vars(self).items() if k not in ("phi", "frame", "msg_mix", "rng")}
        return dict(
            s,
            phi=self.phi.tolist(),
            frame=self.frame.tolist(),
            msg_mix=self.msg_mix.tolist(),
            rng=self.rng.bit_generator.state,
        )

    @classmethod
    def restore(cls, s):
        w = cls.__new__(cls)
        attrs = copy.deepcopy(s)
        rng_state = attrs.pop("rng")
        w.__dict__.update(attrs)
        w.phi = np.array(w.phi)
        w.frame = np.array(w.frame)
        w.msg_mix = np.array(w.msg_mix)
        w.rng = np.random.default_rng(0)
        w.rng.bit_generator.state = rng_state
        return w

    @property
    def treatment(self):
        return self.arm if self.t > BURN else "full_v2_1"

    def live(self):
        return [n for n in self.v if n["alive"]]

    def modal(self):
        return self.frame.T @ self.phi

    def projector(self, owner=-1, kind="elementary"):
        if owner == -1:
            indices = self.fluid()
        else:
            n = self.v[owner]
            if not n["alive"]:
                raise ValueError("vortex is extinct")
            if kind in ("core", "act"):
                indices = n[kind]
            elif kind in ("elementary", "total"):
                indices = n["core"] + n["act"]
                if kind == "total":
                    for other in self.live():
                        p = other["parent"]
                        while p >= 0 and p != owner:
                            p = self.v[p]["parent"]
                        if p == owner:
                            indices += other["core"] + other["act"]
            else:
                raise ValueError(kind)
        frame = self.frame[:, indices]
        return frame @ frame.T

    def fluid(self):
        assigned = {i for n in self.live() for i in n["core"] + n["act"]}
        return sorted(set(range(len(self.phi))) - assigned)

    def node(self, parent, core, act, reserve, ancestors=None):
        i = len(self.v)
        line = list(ancestors or []) + [i]
        u0 = [1.0] + [0.0] * (D_MSG - 1)
        n = dict(
            id=i,
            alive=True,
            parent=parent,
            line=line,
            core=list(core),
            act=list(act),
            reserve=float(reserve),
            born=self.t,
            version=0,
            history=[],
            records=[],
            pending={},
            U=[u0],
            grammar=meta.new_grammar(),
            coordinated=[],
            wire=["sense", "damp", "replenish", "emit"],
            J=float(self.freq[(core[0] // 6) % 4]),
            feedback=0.0,
            last_quality=0.5,
            registers=None,
        )
        self.v.append(n)
        return n

    def balances(self):
        coords = self.modal()
        free = self.fluid()
        entries = [[-1, float(coords[free] @ coords[free]), 0.0, self.pool]]
        for n in self.live():
            c, z = coords[n["core"]], coords[n["act"]]
            entries.append([n["id"], float(c @ c), float(z @ z), n["reserve"]])
        return entries

    def check(self):
        balances = self.balances()
        total = math.fsum(math.fsum(r[1:]) for r in balances)
        norm = float(self.phi @ self.phi)
        residuals = dict(
            ledger=abs(total - self.e0),
            physical=abs(norm + sum(r[3] for r in balances) - self.e0),
            partition=abs(sum(r[1] + r[2] for r in balances) - norm),
            frame=float(np.max(abs(self.frame.T @ self.frame - np.eye(len(self.phi))))),
        )
        for k, v in residuals.items():
            self.maxima[k] = max(self.maxima[k], v)
        if not all(math.isfinite(v) and v <= 1.0e-13 for v in residuals.values()) or min(r[3] for r in balances) < 0:
            raise ArithmeticError((self.t, residuals))
        return balances

    def event(self, kind, inputs, outputs, **meta_data):
        seq = len(self.events) + 1

        def version(i):
            return self.fluid_version if i == -1 else self.v[i]["version"]

        before = [[i, version(i)] for i in sorted(set(inputs))]
        after = [[i, seq] for i in sorted(set(outputs))]
        for i, _ in after:
            if i == -1:
                self.fluid_version = seq
            else:
                self.v[i]["version"] = seq
        self.events.append(
            dict(seq=seq, t=self.t, kind=kind, inputs=before, outputs=after, balances=self.check(), **meta_data)
        )

    def newborn_state(self, n):
        x = self.modal()
        inds = n["core"] + n["act"]
        ctx = [float(x[i]) for i in inds] + [n["reserve"], n["feedback"]]
        return dict(
            t=self.t,
            child=n["id"],
            parent=n["parent"],
            context=ctx,
            frame_digest=dsl.digest([self.phi.tolist(), self.frame.tolist(), self.edges]),
            register_indices=inds,
        )

    def nucleate(self, patch):
        i = patch * 6
        x = self.modal()
        share = min(0.6, float(x[i:i + 6] @ x[i:i + 6]) / max(1.0e-16, float(x[self.fluid()] @ x[self.fluid()])))
        reserve = self.pool * share * 0.65
        self.pool -= reserve
        n = self.node(-1, [i, i + 1], [i + 2, i + 3, i + 4, i + 5], reserve)
        self.event("nucleation", [-1], [-1, n["id"]], patch=patch)

    def fission(self, n, parcel):
        r = 0.42 * n["reserve"]
        n["reserve"] -= r
        n["act"] = [i for i in n["act"] if i not in parcel]
        child = self.node(n["id"], parcel[:2], parcel[2:], r, n["line"])
        if self.treatment != "flat_primitives_only":
            child["grammar"]["macros"] = copy.deepcopy(n["grammar"]["macros"])
            child["grammar"]["macro_stats"] = copy.deepcopy(n["grammar"]["macro_stats"])
            child["grammar"]["frequency"] = copy.deepcopy(n["grammar"]["frequency"])
            child["grammar"]["theta"] = n["grammar"]["theta"].copy()
            child["grammar"]["meta_policy"] = copy.deepcopy(n["grammar"]["meta_policy"])
            child["grammar"]["meta_policy"]["pending_credits"] = []
        self.event("fission", [n["id"]], [n["id"], child["id"]], reserve_transferred=r)
        self.newborn.append(self.newborn_state(child))
        return child

    def integrate(self, ids, *, record=True):
        members = [self.v[i] for i in ids]
        parent = members[0]["parent"]
        if len(set(ids)) < 2 or any(n["parent"] != parent or not n["alive"] for n in members):
            raise ValueError("integration requires living siblings")
        debits = [0.22 * n["reserve"] for n in members]
        funds = sum(debits)
        for n, r in zip(members, debits):
            n["reserve"] -= r
        start = len(self.phi)
        self.frame = np.pad(self.frame, ((0, 2), (0, 2)))
        self.frame[start:, start:] = np.eye(2)
        x = self.frame[:start, :start].T @ self.phi
        phase = math.atan2(sum(x[n["core"][1]] for n in members), sum(x[n["core"][0]] for n in members))
        rad = math.sqrt(0.5 * funds)
        self.phi = np.r_[self.phi, rad * math.cos(phase), rad * math.sin(phase)]
        c = self.node(parent, [start, start + 1], [], 0.5 * funds)
        c["J"] = sum(n["J"] for n in members) / len(members)
        c["coordinated"] = list(ids)
        for n in members:
            n["parent"] = c["id"]

        merged_count = 0
        if record and self.treatment not in ("no_bequest", "flat_primitives_only"):
            do_prune = self.treatment not in ("fixed_meta_E", "scalar_meta_E")
            for m in members:
                meta.merge_library(c["grammar"], m["grammar"], send_outbox=False, prune=do_prune)
            for op in meta.OMEGA:
                c["grammar"]["meta_policy"]["weights"][op] = sum(
                    m["grammar"]["meta_policy"]["weights"].get(op, 0.0) for m in members
                ) / len(members)
            for m in members:
                meta.merge_library(m["grammar"], c["grammar"], send_outbox=False, prune=do_prune)
            merged_count = len(c["grammar"]["macros"])
            self.bequests.append(
                dict(t=self.t, kind="eti_merge", coordinator=c["id"], members=list(ids), merged_macros=merged_count)
            )
        if record:
            self.event(
                "integration",
                ids,
                ids + [c["id"]],
                debits=debits,
                coordinator=c["id"],
                merged_macros=merged_count,
            )
        return c

    def dissolve(self, n):
        parent = n["parent"]
        dest = self.v[parent] if parent >= 0 else None
        kids = [a for a in self.live() if a["parent"] == n["id"]]

        # Upgrade 1: Cultural Library Bequest preserving provenance tags
        bequest_targets = []
        bequest_transferred = 0
        if self.treatment not in ("no_bequest", "flat_primitives_only") and n["grammar"]["macros"]:
            if kids:
                bequest_targets = [a["id"] for a in kids]
            elif dest is not None and self.treatment != "no_upward_macro":
                bequest_targets = [parent]
            elif parent < 0:
                neighbors = []
                for a, b, w in self.edges:
                    if a == n["id"] and b >= 0 and self.v[b]["alive"]:
                        neighbors.append((abs(w), -b, b))
                    elif b == n["id"] and a >= 0 and self.v[a]["alive"]:
                        neighbors.append((abs(w), -a, a))
                if neighbors:
                    _, _, best_nbr = max(neighbors)
                    bequest_targets = [best_nbr]
            do_prune = self.treatment not in ("fixed_meta_E", "scalar_meta_E")
            for tid in bequest_targets:
                bequest_transferred += meta.merge_library(
                    self.v[tid]["grammar"], n["grammar"], send_outbox=False, prune=do_prune
                )
            if bequest_targets:
                self.bequests.append(
                    dict(
                        t=self.t,
                        kind="dissolution_bequest",
                        source=n["id"],
                        targets=bequest_targets,
                        macros_sent=len(n["grammar"]["macros"]),
                        macros_added=bequest_transferred,
                    )
                )

        recycled = n["reserve"]
        if dest is None:
            self.pool += recycled
        else:
            dest["reserve"] += recycled
            dest["act"].extend(n["core"] + n["act"])
        for a in kids:
            a["parent"] = parent
        n["alive"], n["reserve"] = False, 0.0
        self.event(
            "dissolution",
            [n["id"], parent] + [a["id"] for a in kids],
            [parent] + [a["id"] for a in kids],
            former=n["id"],
            receiver=parent,
            recycled_reserve=recycled,
            recycled_rank=len(n["core"] + n["act"]),
            bequest_targets=bequest_targets,
            bequest_macros=len(n["grammar"]["macros"]),
        )

    def graph(self):
        x = self.modal()
        free = self.fluid()
        self.edges = []
        phases = {n["id"]: math.atan2(x[n["core"][1]], x[n["core"][0]]) for n in self.live()}
        for n in self.live():
            i = n["id"]
            if n["parent"] < 0 and free and self.treatment != "no_lateral_G":
                self.edges.append([-1, i, 0.025])
            for b in self.live():
                j = b["id"]
                if j <= i:
                    continue
                hierarchical = n["parent"] == j or b["parent"] == i
                diff = phases[j] - phases[i]
                if not hierarchical and (self.treatment == "no_lateral_G" or math.cos(diff) < -0.55):
                    continue
                weight = 0.16 if hierarchical else 0.09
                if self.treatment != "unregulated_sync":
                    weight *= math.cos(diff) - 0.25
                self.edges.append([i, j, weight])

    def flow(self, clamp=None):
        x = self.modal()
        initial = x.copy()
        free = set(self.fluid())
        for patch in range(4):
            i = 6 * patch
            if {i, i + 1, i + 2} <= free:
                u = x[i] ** 2 + x[i + 1] ** 2
                mass = u + x[i + 2] ** 2
                if 0 < u < mass:
                    en = mass / (1 + (mass / u - 1) * math.exp(-3 * mass))
                    x[i:i + 2] *= math.sqrt(en / u)
                    x[i + 2] = math.copysign(math.sqrt(max(0.0, mass - en)), x[i + 2])
                pair_turn(x, i, i + 1, self.freq[patch] + self.drive[patch])
            if {i + 3, i + 4} <= free:
                pair_turn(x, i + 3, i + 4, 0.75 * self.freq[patch])
        for n in self.live():
            i, j = n["core"][:2]
            pair_turn(x, i, j, n["J"] + 0.025 * n["feedback"] + self.drive[(i // 6) % 4])
            if n["act"]:
                # Norm-conserving boundary coupling between core and act[0]
                pair_turn(x, j, n["act"][0], 0.14 * n["J"])
            if len(n["act"]) >= 3:
                a, b = n["act"][-3:-1]
                pair_turn(x, a, b, 0.78 * n["J"])
        for i, j, w in self.edges:
            a = self.v[j]
            if i < 0:
                if free:
                    pair_turn(x, min(free), a["core"][0], w)
                continue
            b = self.v[i]
            c, member = (a, b) if i in a["coordinated"] and b["parent"] == j else (b, a)
            coordinated = member["id"] in c["coordinated"] and member["parent"] == c["id"]
            if coordinated and c["id"] == clamp:
                continue
            ci, cj = b["core"][0], a["core"][0]
            pair_turn(x, ci, cj, w)
            if coordinated:
                mi = member["core"][0]
                ki = c["core"][0]
                target = self.reference(member)
                err = target - float(x[member["core"]] @ x[member["core"]])
                pair_turn(x, ki, mi, float(np.clip(3 * err * np.sign(x[ki] * x[mi]), -0.22, 0.22)))
            bi, bj = b["core"][:2]
            ai, aj = a["core"][:2]
            pull = w * math.sin(math.atan2(x[aj], x[ai]) - math.atan2(x[bj], x[bi]))
            pair_turn(x, bi, bj, pull)
            pair_turn(x, ai, aj, -pull)
        self.phi += self.frame @ (x - initial)
        for n in self.live():
            if n["act"]:
                rotate_columns(self.frame, n["core"][0], n["act"][0], 0.006 * math.tanh(x[n["core"][1]]))
        for i, j, w in self.edges:
            left = min(free) if i < 0 and free else (self.v[i]["core"][0] if i >= 0 else None)
            if left is not None:
                rotate_columns(self.frame, left, self.v[j]["core"][0], 0.012 * w)
        q, r = np.linalg.qr(self.frame)
        self.frame = q * np.where(np.diag(r) < 0.0, -1.0, 1.0)

    @staticmethod
    def reference(n):
        return float(np.mean([r[3] for r in n["history"][-12:]])) if n["history"] else 0.025

    def physiology(self):
        x = self.modal()
        messages = {}
        targets = {}
        for n in self.live():
            i, j = n["core"][:2]
            env = sum(
                w
                * (
                    x[self.v[left if right == n["id"] else right]["core"][0]]
                    if min(left, right) >= 0
                    else (x[self.fluid()[0]] if self.fluid() else 0.0)
                )
                for left, right, w in self.edges
                if n["id"] in (left, right)
            )
            energy = float(x[n["core"]] @ x[n["core"]])
            n["history"].append([self.t, float(x[i]), float(x[j]), energy, float(env)])
            n["history"] = n["history"][-72:]

            act0 = float(x[n["act"][0]]) if n["act"] else 0.0
            causal = np.array([float(x[i]), float(x[j]), float(env), act0], dtype=float)
            nuis_rng = np.random.default_rng([self.seed, self.t, n["id"], 901])
            t_vec = self.t * _NUIS_OMEGA + (n["id"] * 1.37 + self.seed * 0.53) + _NUIS_PHASES
            nuisance = _NUIS_AMPS * np.sin(t_vec) + nuis_rng.normal(0.0, 0.06, D_MSG - 4)
            msg_16 = (self.msg_mix @ np.concatenate((causal, nuisance))).tolist()
            messages[n["id"]] = msg_16
            targets[n["id"]] = float(x[i] + 0.35 * env + 0.30 * act0)

        for n in self.live():
            neighbors = {k for a, b, _ in self.edges if n["id"] in (a, b) for k in (a, b) if k >= 0 and k != n["id"]}
            for sk, (tick, msg) in n["pending"].items():
                sender = int(sk)
                if sender in targets:
                    n["records"].append([tick, sender, msg, targets[sender]])
            n["records"] = n["records"][-192:]
            n["pending"] = {str(k): [self.t, messages[k]] for k in sorted(neighbors)}
            if neighbors:
                mean = np.mean([messages[k] for k in sorted(neighbors)], axis=0)
                u = np.array(n["U"])
                seen = (mean @ u.T) @ u
                n["feedback"] = float(np.tanh(2.5 * sum(seen) + n["last_quality"] - 0.5))
            if self.t > BURN and self.t % 8 == 0 and len(n["U"]) < D_MAX:
                rng = np.random.default_rng([self.seed, self.t, n["id"], 402])
                ev = receptor(n["records"], n["U"], n["reserve"], self.treatment, rng)
                if ev:
                    self.axes.append(dict(ev, t=self.t, owner=n["id"]))
                    if ev["accepted"]:
                        n["U"].append(ev["axis"])
                        n["reserve"] -= AXIS_COST
                        self.pool += AXIS_COST
        return messages

    def consumption(self):
        alive = self.live()
        supply = min(self.pool, UPKEEP * len(alive) * 0.64)
        weights = [max(1.0e-6, n["history"][-1][3]) * (0.5 + n["last_quality"]) for n in alive]
        total = sum(weights)
        for n, weight in zip(alive, weights):
            food = supply * weight / total
            self.pool -= food
            n["reserve"] += food
            pay = min(n["reserve"], UPKEEP * (1 + 0.04 * len(n["act"])))
            n["reserve"] -= pay
            self.pool += pay

    def structures(self):
        if self.treatment == "fixed_hierarchy":
            return
        x = self.modal()
        free = set(self.fluid())
        for p in range(4):
            i = 6 * p
            xy = [float(x[i]), float(x[i + 1])]
            prev = self.prev_xy[p]
            self.prev_xy[p] = xy
            u = sum(a * a for a in xy)
            spin = (prev[0] * xy[1] - prev[1] * xy[0]) if prev else 0.0
            above = u > 0.58 * (u + x[i + 2] ** 2) and spin > 0 and set(range(i, i + 6)) <= free
            self.dwell[p] = self.dwell[p] + 1 if above else 0
            if self.dwell[p] >= 3:
                self.nucleate(p)
                self.dwell[p] = 0
        for n in list(self.live()):
            age = self.t - n["born"]
            if age >= 6 and n["reserve"] < UPKEEP:
                self.dissolve(n)
            elif age >= 5 and len(n["act"]) >= 4 and n["reserve"] > 12 * UPKEEP:
                parcel = n["act"][-3:]
                energy = float(x[parcel] @ x[parcel])
                if energy > 0.12 * float(x[n["core"] + n["act"]] @ x[n["core"] + n["act"]]):
                    self.fission(n, parcel)

    def audit_pair(self, ids):
        a, b = [self.v[i] for i in ids]
        stat = pair_statistics(a["history"], b["history"])
        if stat is None:
            return None
        base = copy.copy(self)
        base.phi, base.frame = self.phi.copy(), self.frame.copy()
        base.v = [dict(n) for n in self.v]
        c = base.integrate(ids, record=False)
        base.graph()
        indices = [n["core"] for n in (a, b)]
        ref = np.array([self.reference(n) for n in (a, b)])

        def read(w):
            xx = w.modal()
            return np.array([float(xx[ix] @ xx[ix]) for ix in indices])

        raw = {}
        start_hashes = []
        for injured in (False, True):
            initial = base.phi.copy()
            if injured:
                x = base.modal()
                alt = x.copy()
                pair_turn(alt, indices[0][0], c["core"][1], 0.55)
                initial += base.frame @ (alt - x)
            start_hashes.append(dsl.digest([initial.tolist(), base.frame.tolist(), base.edges]))
            for disabled in (False, True):
                sim = copy.copy(base)
                sim.phi, sim.frame = initial.copy(), base.frame.copy()
                rows = [read(sim).tolist()]
                for _ in range(6):
                    sim.flow(clamp=c["id"] if disabled else None)
                    rows.append(read(sim).tolist())
                raw[("injured_" if injured else "clean_") + ("off" if disabled else "on")] = rows

        def quality(key):
            return -float(np.mean(((np.array(raw[key])[1:] - ref) / np.maximum(0.005, ref)) ** 2))

        def recovery(suffix):
            dif = np.array(raw["injured_" + suffix]) - np.array(raw["clean_" + suffix])
            return 1 - float(np.linalg.norm(dif[-1]) / max(1.0e-12, np.linalg.norm(dif[0])))

        q_on, q_off = quality("clean_on"), quality("clean_off")
        rep_on, rep_off = recovery("on"), recovery("off")
        flags = [
            stat["d_eff"] > D_MIN and stat["coherence"] < COHERENCE_MAX,
            stat["delta_L"] > 0,
            q_on - q_off > CAUSAL_MIN,
            rep_on > rep_off,
        ]
        return dict(
            stat,
            t=self.t,
            ids=ids,
            reference=ref.tolist(),
            trajectories=raw,
            starts=start_hashes,
            q_on=q_on,
            q_off=q_off,
            repair_on=rep_on,
            repair_off=rep_off,
            criteria=flags,
        )

    def coalition(self):
        candidates = []
        for a, b, _ in self.edges:
            if a >= 0 and self.v[a]["parent"] == self.v[b]["parent"] and min(self.v[i]["reserve"] for i in (a, b)) > 3 * UPKEEP:
                p = self.v[a]["parent"]
                if p >= 0 and a in self.v[p]["coordinated"] and b in self.v[p]["coordinated"]:
                    continue
                if min(len(self.v[i]["history"]) for i in (a, b)) >= 24:
                    candidates.append([a, b])
        if not candidates:
            return
        ids = dsl.keyed(self.seed, self.t, "coalition").choice(candidates)
        ev = self.audit_pair(ids)
        if ev:
            accept = all(ev["criteria"])
            if self.treatment == "corr_only_fusion":
                accept = ev["coherence"] > 0.65
            if self.treatment in ("top_down_only", "fixed_hierarchy"):
                accept = False
            self.eti.append(dict(ev, accepted=bool(accept)))
            if accept:
                self.integrate(ids)
                self.graph()

    def ecology_learning(self, messages):
        x = self.modal()
        for n in self.live():
            if n["id"] not in messages:
                continue
            msg = messages[n["id"]]
            salt = [self.seed, self.t, n["id"]]
            i, j = n["core"][:2]
            phase = math.atan2(float(x[j]), float(x[i])) % (2 * math.pi)
            sector = int(phase * len(dsl.GOALS) / (2 * math.pi))
            goal = dsl.GOALS[(sector + int(n["reserve"] < 8 * UPKEEP) + len(n["coordinated"])) % len(dsl.GOALS)]
            p = 0.0 if self.treatment == "noise_free_training" else P
            probe = dsl.make_probe(salt, msg, p, pairs=128)
            out, accepted = meta.learn(n, probe, goal, self.treatment, self.t)
            n["wire"] = dsl.wire_word(n["grammar"])
            n["last_quality"] = out["quality"]
            n["registers"] = list(dsl.execute(probe, out["word"]))
            if accepted is not None and n["coordinated"] and self.treatment not in ("no_bequest", "flat_primitives_only"):
                for mid in n["coordinated"]:
                    if self.v[mid]["alive"]:
                        meta.add_macro(
                            self.v[mid]["grammar"],
                            accepted,
                            mdl_gain=n["grammar"]["macro_stats"].get(meta.macro_key(accepted), {}).get("mdl", 0.5),
                            origin_op="coordinator_share",
                            send_outbox=False,
                        )
            self.learning.append(
                dict(
                    t=self.t,
                    owner=n["id"],
                    goal=goal,
                    quality=out["quality"],
                    solved=out["first"] is not None,
                    costs=out["costs"],
                    first_proposals=out["first"]["costs"]["proposals"] if out["first"] else None,
                    promoted=accepted,
                    theta=n["grammar"]["theta"].copy(),
                    meta_weights=dict(n["grammar"]["meta_policy"]["weights"]),
                    prune_count=n["grammar"]["meta_policy"]["prune_count"],
                )
            )
        outgoing = [
            (n, n["grammar"]["outbox"][0])
            for n in self.live()
            if n["parent"] >= 0 and n["grammar"]["outbox"]
        ]
        for n, tree in outgoing:
            if self.treatment in ("no_upward_macro", "flat_primitives_only"):
                continue
            parent = self.v[n["parent"]]
            tx_bits, width = codec.serialize_macro(tree)
            rng = dsl.keyed(self.seed, self.t, n["id"], "message")
            prob = 0.0 if self.treatment == "noise_free_training" else P
            noise = [sum((rng.random() < prob) << i for i in range(width)) for _ in range(3)]
            rx_bits = dsl.transmit(n["wire"], tx_bits, width, noise)
            # Oracle-free receiver-only reconstruction: NEVER accesses tx_bits or tree
            rx_tree = codec.deserialize_macro(rx_bits, width)
            crc_valid = rx_tree is not None
            retransmits = int(n["grammar"].get("outbox_head_retries", 0))
            dropped = False
            before = copy.deepcopy(parent["grammar"]["macros"])
            changed = False
            if crc_valid:
                n["grammar"]["outbox"].pop(0)
                n["grammar"]["outbox_head_retries"] = 0
                changed = meta.add_macro(
                    parent["grammar"],
                    rx_tree,
                    mdl_gain=0.0,
                    origin_op="transfer",
                    send_outbox=True,
                )
            else:
                n["grammar"]["outbox_head_retries"] = retransmits + 1
                if n["grammar"]["outbox_head_retries"] >= MAX_RETRANSMITS:
                    n["grammar"]["outbox"].pop(0)
                    n["grammar"]["outbox_head_retries"] = 0
                    dropped = True
            # Post-hoc audit telemetry ONLY (never inspected by receiver)
            exact_match = bool(crc_valid and rx_tree == tree)
            crc_false_accept = bool(crc_valid and rx_tree != tree)
            self.messages.append(
                dict(
                    t=self.t,
                    sender=n["id"],
                    receiver=parent["id"],
                    width=width,
                    wire=list(n["wire"]),
                    tx_bits=str(tx_bits),
                    rx_bits=str(rx_bits),
                    decoded=crc_valid,
                    crc_valid=crc_valid,
                    exact_match=exact_match,
                    crc_false_accept=crc_false_accept,
                    retransmits=retransmits,
                    dropped=dropped,
                    changed=changed,
                    tree=tree,
                    rx_tree=rx_tree,
                    before=before if changed else None,
                    after=copy.deepcopy(parent["grammar"]["macros"]) if changed else None,
                )
            )

    def observe(self):
        live = self.live()
        x = self.modal()
        phases = [math.atan2(x[n["core"][1]], x[n["core"][0]]) for n in live]
        env = [n["history"][-1][4] for n in live if n["history"]]
        sync = float(abs(np.mean(np.exp(1j * np.array(phases))))) if len(phases) >= 2 else None
        diversity = (
            float(np.mean([1 - math.cos(a - b) for i, a in enumerate(phases) for b in phases[i + 1:]]))
            if len(phases) >= 2
            else None
        )
        bins = sorted(
            {
                int((a % (2 * math.pi)) / (math.pi / 4)) * 8
                + int(np.clip(math.floor(e / 0.015) + 4, 0, 7))
                for a, e in zip(phases, [n["history"][-1][4] if n["history"] else 0.0 for n in live])
            }
        )
        at_risk = [n["id"] for n in live if n["reserve"] < 12 * UPKEEP]
        self.obs.append(
            dict(
                t=self.t,
                live=[n["id"] for n in live],
                sync=sync,
                diversity=diversity,
                env_sd=float(np.std(env)) if env else None,
                bins=bins,
                at_risk=at_risk,
                pool=self.pool,
                edges=len(self.edges),
                balances=self.check(),
            )
        )

    def epoch(self):
        live = self.live()
        roots = [n for n in live if n["parent"] < 0]

        def subtree_min_id(r):
            rid = r["id"]
            best = rid
            for other in live:
                p = other["parent"]
                while p >= 0 and p != rid:
                    p = self.v[p]["parent"]
                if p == rid and other["id"] < best:
                    best = other["id"]
            return (best, rid)

        root = min(roots, key=subtree_min_id) if roots else None
        self.snapshots[str(self.t)] = dict(
            owner=root["id"] if root else None,
            macros=copy.deepcopy(root["grammar"]["macros"]) if root else [],
            theta=root["grammar"]["theta"].copy() if root else [],
            meta_policy=copy.deepcopy(root["grammar"]["meta_policy"]) if root else None,
            nodes=len(live),
        )

    def advance(self):
        self.t += 1
        self.drive = self.rng.uniform(-0.012, 0.012, 4).tolist()
        self.graph()
        self.flow()
        self.structures()
        self.graph()
        signals = self.physiology()
        self.consumption()
        if self.t > BURN and self.t % 3 == 0:
            self.ecology_learning(signals)
        if self.t > BURN and self.t % 4 == 0:
            self.coalition()
        self.observe()
        if self.t in EPOCHS:
            self.epoch()

    def run(self, end):
        if end < self.t:
            raise ValueError("target precedes checkpoint")
        while self.t < end:
            self.advance()
        return self
