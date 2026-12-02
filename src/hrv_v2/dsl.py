"""18-operator typed Cell -> Cell DSL, bit-parallel counterfactual probes, and diverse-prefix search."""
import hashlib
import json
import math
import random

# 18 distinct, non-redundant operators grouped across 5 functional subsystems:
# 1. Core Homeostasis: sense, damp, replenish
# 2. Spotlight & Parity/Majority Repair: emit, focus, mirror_b, mirror_c, vote
# 3. Frame Relay: open_frame, pack_frame, verify_frame
# 4. Lateral Cooperation: invite, couple, align_peer, commit_coop
# 5. Morphogenesis / Fission: bud, differentiate, mature
OPS = (
    "sense", "damp", "replenish",
    "emit", "focus", "mirror_b", "mirror_c", "vote",
    "open_frame", "pack_frame", "verify_frame",
    "invite", "couple", "align_peer", "commit_coop",
    "bud", "differentiate", "mature",
)
REPAIR = {"focus", "mirror_b", "mirror_c", "vote"}
GOALS = (
    "homeostasis",
    "relay",
    "repair",
    "framing",
    "cooperation",
    "morphogenesis",
    "fault_tolerant_coop",
    "full_life_cycle",
)
THRESHOLDS = {
    "homeostasis": 0.98,
    "relay": 0.85,
    "repair": 0.95,
    "framing": 0.85,
    "cooperation": 0.85,
    "morphogenesis": 0.85,
    "fault_tolerant_coop": 0.95,
    "full_life_cycle": 0.95,
}
LIMITS = {"proposals": 300, "primitive": 460, "steps": 460, "energy": 640}
ENERGY = {
    "sense": 1, "damp": 1, "replenish": 1,
    "emit": 1, "focus": 1, "mirror_b": 1, "mirror_c": 1, "vote": 1,
    "open_frame": 1, "pack_frame": 1, "verify_frame": 1,
    "invite": 1, "couple": 2, "align_peer": 1, "commit_coop": 2,
    "bud": 2, "differentiate": 2, "mature": 2,
}
M_MAX = 20

# Gate register indices that initialize to 0 (must be unlocked via protocol ops)
ZERO_INIT_REGS = (6, 7, 8, 9, 10, 12, 13, 14)
NUM_REGS = 17


def digest(obj):
    return hashlib.sha256(
        json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    ).hexdigest()


def keyed(*items):
    return random.Random(int(digest(items)[:16], 16))


def make_probe(seed, context, p=0.10, pairs=128):
    """Build a bit-parallel probe from local context and wire-flip noise tape."""
    rng = keyed(seed, "wire tape")

    def duplicate_flags(flags):
        return sum((3 << (2 * i)) for i, flag in enumerate(flags) if flag)

    allbits = (1 << (2 * pairs)) - 1
    source = allbits // 3
    ctx = (list(context) * 16)[:10]
    noisy = [
        duplicate_flags([rng.random() < 0.5 + 0.4 * math.tanh(float(x)) for _ in range(pairs)])
        for x in ctx
    ]
    # Registers:
    # 0:core, 1:anchor, 2:direct, 3:lane_a, 4:lane_b, 5:lane_c, 6:focus,
    # 7:frame_head, 8:frame_body, 9:framed_msg, 10:coop_gate, 11:peer, 12:coop_ack, 13:coop_out,
    # 14:morph_gate, 15:bud, 16:child
    init = [
        noisy[0], noisy[1], noisy[2], noisy[3], noisy[4], noisy[5],
        0, 0, 0, 0, 0, noisy[6], 0, 0, 0, noisy[7], noisy[8],
    ]
    noise = [duplicate_flags([rng.random() < p for _ in range(pairs)]) for _ in range(3)]
    return {"n": 2 * pairs, "source": source, "init": init, "noise": noise, "salt": str(seed)}


def step(cell, op, probe):
    (
        core, anchor, direct, lane_a, lane_b, lane_c, focus,
        frame_head, frame_body, framed_msg,
        coop_gate, peer, coop_ack, coop_out,
        morph_gate, bud, child,
    ) = cell
    allbits = (1 << probe["n"]) - 1
    n0, n1, n2 = probe["noise"]
    src = probe["source"]
    if op == "sense":
        anchor = src
    elif op == "damp":
        core = core & anchor
    elif op == "replenish":
        core = core | anchor
    elif op == "emit":
        lane_a = direct = core ^ n0
    elif op == "focus":
        focus = allbits
    elif op == "mirror_b":
        lane_b = (lane_b & ~focus) | ((core ^ n1) & focus)
    elif op == "mirror_c":
        lane_c = (lane_c & ~focus) | ((core ^ n2) & focus)
    elif op == "vote":
        direct = (lane_a & lane_b) | (lane_a & lane_c) | (lane_b & lane_c)
    elif op == "open_frame":
        frame_head = allbits
    elif op == "pack_frame":
        frame_body = direct & frame_head
    elif op == "verify_frame":
        framed_msg = frame_body & ~(direct ^ frame_body)
    elif op == "invite":
        coop_gate = allbits
    elif op == "couple":
        peer = (peer & ~coop_gate) | (direct & coop_gate)
    elif op == "align_peer":
        coop_ack = coop_gate & ~(peer ^ direct)
    elif op == "commit_coop":
        coop_out = peer & coop_ack
    elif op == "bud":
        morph_gate = allbits & ~(core ^ anchor)
    elif op == "differentiate":
        bud = (bud & ~morph_gate) | (core & morph_gate)
    elif op == "mature":
        child = (child & ~morph_gate) | (bud & morph_gate & ~(core ^ bud))
    else:
        raise ValueError(op)
    return (
        core, anchor, direct, lane_a, lane_b, lane_c, focus,
        frame_head, frame_body, framed_msg,
        coop_gate, peer, coop_ack, coop_out,
        morph_gate, bud, child,
    )


def execute(probe, word):
    cell = tuple(probe["init"])
    for op in word:
        cell = step(cell, op, probe)
    return cell


def scores(cell, probe, goal):
    src, n = probe["source"], probe["n"]
    allbits = (1 << n) - 1

    def match(idx):
        return 1.0 - (cell[idx] ^ src).bit_count() / n

    m_core, m_dir, m_fmsg, m_cout, m_child = match(0), match(2), match(9), match(13), match(16)
    targets = {
        "homeostasis": (m_core,),
        "relay": (m_dir,),
        "repair": (m_dir,),
        "framing": (m_fmsg,),
        "cooperation": (m_cout,),
        "morphogenesis": (m_child,),
        "fault_tolerant_coop": (m_dir, m_fmsg, m_cout),
        "full_life_cycle": (m_core, m_dir, m_fmsg, m_cout, m_child),
    }[goal]
    quality = min(targets)

    # Typed pipeline readiness guide for best-first/diverse-prefix tie-breaking
    m_anchor = match(1)
    lanes = (match(3) + match(4) + match(5)) / 3.0
    g_focus = 0.08 if cell[6] == allbits else 0.0
    g_fhead = 0.08 if cell[7] == allbits else 0.0
    g_fbody = 0.08 * match(8) if cell[8] != 0 else 0.0
    g_cgate = 0.08 if cell[10] == allbits else 0.0
    g_peer = 0.10 * match(11)
    g_cack = 0.08 * (cell[12].bit_count() / n)
    g_mgate = 0.08 * (cell[14].bit_count() / n)
    g_bud = 0.10 * match(15)

    if goal == "homeostasis":
        guide = m_core + 0.15 * m_anchor
    elif goal == "relay":
        guide = m_core + m_dir + 0.10 * m_anchor
    elif goal == "repair":
        guide = m_core + m_dir + 0.10 * m_anchor + g_focus + 0.30 * lanes
    elif goal == "framing":
        guide = m_core + m_dir + m_fmsg + 0.10 * m_anchor + g_fhead + g_fbody
    elif goal == "cooperation":
        guide = (
            m_core + m_dir + m_cout
            + 0.10 * m_anchor + g_cgate + g_peer + g_cack
        )
    elif goal == "morphogenesis":
        guide = m_core + m_child + 0.10 * m_anchor + g_mgate + g_bud
    elif goal == "fault_tolerant_coop":
        guide = (
            m_core + m_dir + m_fmsg + m_cout
            + 0.10 * m_anchor + g_focus + 0.30 * lanes + g_fhead + g_fbody + g_cgate + g_peer + g_cack
        )
    elif goal == "full_life_cycle":
        guide = (
            m_core + m_dir + m_fmsg + m_cout + m_child
            + 0.10 * m_anchor + g_focus + 0.30 * lanes
            + g_fhead + g_fbody + g_cgate + g_peer + g_cack + g_mgate + g_bud
        )
    else:
        raise ValueError(goal)
    return quality, guide


def leaves(tree):
    if isinstance(tree, str):
        return (tree,)
    return tuple(op for part in tree["parts"] for op in leaves(part))


def genealogy(tree):
    if isinstance(tree, str):
        return []
    return [tree["line"]] + [v for part in tree["parts"] for v in genealogy(part)]


def cross_lineage(parts):
    lines = [tuple(line) for part in parts for line in genealogy(part)]
    return any(
        a[:len(b)] != b and b[:len(a)] != a
        for i, a in enumerate(lines)
        for b in lines[i + 1:]
    )


def compound_intervention(parts, probe, goal):
    """Delete disjoint learned subexpressions of incomparable lineages in the candidate trace."""
    spans = []

    def visit(tree, at):
        if isinstance(tree, str):
            return at + 1
        start = at
        for child in tree["parts"]:
            at = visit(child, at)
        spans.append((start, at, tree["line"]))
        return at

    word = tuple(op for part in parts for op in leaves(part))
    end = 0
    for part in parts:
        end = visit(part, end)
    for i, (a, b, line) in enumerate(spans):
        for c, d, other in spans[i + 1:]:
            if not (b <= c or d <= a) or line[:len(other)] == other or other[:len(line)] == line:
                continue
            q = [scores(execute(probe, word[:l] + word[r:]), probe, goal)[0] for l, r in ((a, b), (c, d))]
            if max(q) < THRESHOLDS[goal]:
                return dict(word=list(word), parts=parts, spans=[[a, b, line], [c, d, other]], knockouts=q)
    return None


def search(probe, macros, goal, *, repair=True, limits=None):
    """Fair uniform-budget diverse-prefix best-first search; macros pay full primitive & energy costs."""
    limits = LIMITS if limits is None else limits
    ops = [op for op in OPS if repair or op not in REPAIR]
    entries = [(op, (op,)) for op in ops] + [(m, leaves(m)) for m in macros]
    rng = keyed(probe["salt"], goal, "proposal ordering")
    rng.shuffle(entries)

    used = dict.fromkeys(LIMITS, 0)
    start = tuple(probe["init"])
    frontier = [((), [], start)]
    best = (scores(start, probe, goal), (), [])
    seen_words = {()}
    seen_states = {start: 0}
    first = None
    composite = None

    for _ in range(10):
        next_layer = []
        for prefix, parts, cell in frontier:
            for token, word in entries:
                flat = prefix + word
                if flat in seen_words:
                    continue
                seen_words.add(flat)
                cost = {
                    "proposals": 1,
                    "primitive": len(word),
                    "steps": len(word),
                    "energy": sum(ENERGY[op] for op in word),
                }
                if any(used[k] + v > limits[k] for k, v in cost.items()):
                    continue
                for k, v in cost.items():
                    used[k] += v
                updated = cell
                for op in word:
                    updated = step(updated, op, probe)
                sc = scores(updated, probe, goal)
                expr = parts + [token]
                if sc > best[0] or (sc == best[0] and len(flat) < len(best[1])):
                    best = (sc, flat, expr)
                if sc[0] >= THRESHOLDS[goal] and first is None:
                    first = dict(costs=used.copy(), word=list(flat), parts=expr, quality=sc[0])
                if sc[0] >= THRESHOLDS[goal] and composite is None and cross_lineage(expr):
                    composite = expr
                prev_len = seen_states.get(updated)
                if prev_len is None or len(flat) < prev_len:
                    seen_states[updated] = len(flat)
                    next_layer.append((sc, flat, expr, updated))
        if not next_layer or used["proposals"] >= limits["proposals"]:
            break
        next_layer.sort(key=lambda item: (item[0], -len(item[1])), reverse=True)
        chosen = []
        sigs = set()
        for item in next_layer:
            st = item[3]
            sig = tuple(1 if st[idx] != start[idx] else 0 for idx in (0, 2, 6, 7, 9, 10, 12, 13, 14, 16))
            if sig not in sigs:
                chosen.append((item[1], item[2], item[3]))
                sigs.add(sig)
                if len(chosen) >= 3:
                    break
        for item in next_layer:
            if len(chosen) >= 3:
                break
            cand = (item[1], item[2], item[3])
            if cand not in chosen:
                chosen.append(cand)
        frontier = chosen

    return dict(
        quality=best[0][0],
        word=list(best[1]),
        parts=best[2],
        first=first,
        composite=composite,
        costs=used,
    )


def randomized(macros, seed):
    """Arity- and primitive-count-matched bijection over the 18-op alphabet."""
    perm = list(OPS)
    keyed(seed, "matched random alphabet v2").shuffle(perm)
    mapping = dict(zip(OPS, perm))

    def subst(tree):
        if isinstance(tree, str):
            return mapping[tree]
        return {"line": tree["line"], "parts": [subst(x) for x in tree["parts"]]}

    return [subst(m) for m in macros]


def wire_word(grammar):
    if not grammar["wire_scores"]:
        return ["sense", "damp", "replenish", "emit"]

    def value(row):
        word, (good, n) = row
        return ((good + 1) / (n + 2) - 0.001 * len(word.split()), n)

    return max(sorted(grammar["wire_scores"].items()), key=value)[0].split()


def transmit(word, source, n, noise, initial=0):
    mask = (1 << n) - 1
    init = [0 if i in ZERO_INIT_REGS else (initial & mask) for i in range(NUM_REGS)]
    probe = {"source": source, "n": n, "noise": noise, "init": init}
    return execute(probe, word)[2]


def encode(tree):
    word = leaves(tree)
    value = 0
    for op in word:
        value = (value << 5) | OPS.index(op)
    return value, 5 * len(word)
