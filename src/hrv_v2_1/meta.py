"""Stitch-style MDL subtree compression and structural meta-rule evolution E_v."""
import copy
import math
from . import dsl

OMEGA = (
    "bigram_compress",
    "trigram_compress",
    "cross_lineage_splice",
    "utility_prune",
    "goal_bridge_abstract",
)
W_CREDIT = 6
CORPUS_MAX = 24
SOFT_MACRO_CAP = 11


def new_grammar():
    return {
        "macros": [],
        "frequency": {},
        "macro_stats": {},
        "corpus": [],
        "theta": [0.0, 0.0, 0.0],
        "pending": None,
        "meta_policy": {
            "weights": {op: 0.0 for op in OMEGA},
            "credits": {op: {"attempts": 0, "uses": 0, "reward": 0.0} for op in OMEGA},
            "pending_credits": [],
            "prune_count": 0,
            "prune_credit": 0.0,
            "generation": 0,
        },
        "trials": 0,
        "wire_scores": {},
        "outbox": [],
        "outbox_head_retries": 0,
    }


def macro_key(tree):
    return " ".join(dsl.leaves(tree))


def _non_overlapping_occurrences(corpus_leaves, pat_leaves):
    m = len(pat_leaves)
    count = 0
    for trace in corpus_leaves:
        i = 0
        limit = len(trace) - m
        while i <= limit:
            if trace[i:i + m] == pat_leaves:
                count += 1
                i += m
            else:
                i += 1
    return count


def corpus_mdl_gain(corpus_parts, cand_parts, num_macros):
    """Stitch-style corpus MDL compression gain (bits) after AST syntax-tree description cost."""
    r = len(cand_parts)
    if r < 2 or not corpus_parts:
        return -1.0, 0
    corpus_tok_leaves = [tuple(dsl.leaves(p) for p in trace) for trace in corpus_parts]
    pat_tok_leaves = tuple(dsl.leaves(p) for p in cand_parts)
    occ = _non_overlapping_occurrences(corpus_tok_leaves, pat_tok_leaves)
    if occ < 2:
        return -1.0, occ
    v0 = len(dsl.OPS) + num_macros
    b0 = math.log2(v0)
    b1 = math.log2(v0 + 1)
    n0 = sum(len(t) for t in corpus_parts)
    n1 = n0 - occ * (r - 1)
    dl_before = n0 * b0
    dl_after = n1 * b1 + (r + 0.5) * b1
    return dl_before - dl_after, occ


def _stat_utility(g, tree):
    key = macro_key(tree)
    st = g["macro_stats"].get(key)
    if st is None:
        return (float(g["frequency"].get(key, 0)), 0, -len(dsl.leaves(tree)), key)
    return (
        st.get("credit", 0.0) + 0.5 * st.get("mdl", 0.0) + 0.25 * st.get("uses", 0),
        st.get("uses", 0),
        -len(dsl.leaves(tree)),
        key,
    )


def add_macro(g, tree, *, mdl_gain=0.0, origin_op="transfer", send_outbox=True):
    flat = dsl.leaves(tree)
    key = " ".join(flat)
    if len(flat) < 2 or len(flat) > 18:
        return False
    for idx, existing in enumerate(g["macros"]):
        if dsl.leaves(existing) == flat:
            # Keep cross-lineage provenance if newly received tree is richer
            if dsl.cross_lineage([tree]) and not dsl.cross_lineage([existing]):
                g["macros"][idx] = copy.deepcopy(tree)
                st = g["macro_stats"].setdefault(key, {"mdl": mdl_gain, "uses": 0, "credit": 0.0, "origin_op": origin_op})
                st["mdl"] = max(st["mdl"], float(mdl_gain))
                return True
            return False
    if len(g["macros"]) >= dsl.M_MAX:
        weakest = min(range(len(g["macros"])), key=lambda i: _stat_utility(g, g["macros"][i]))
        evicted = g["macros"].pop(weakest)
        g["macro_stats"].pop(macro_key(evicted), None)
    copied = copy.deepcopy(tree)
    g["macros"].append(copied)
    g["macro_stats"][key] = {
        "mdl": float(mdl_gain),
        "uses": 0,
        "credit": float(mdl_gain) * 0.1,
        "origin_op": origin_op,
    }
    if send_outbox:
        g["outbox"].append(copied)
    return True


def _refactor_trace(trace_parts, macros, macro_stats):
    """Rewrite a trace greedily using current validated macros (Stitch-style corpus refactoring)."""
    if not macros:
        return list(trace_parts)
    flat = tuple(op for p in trace_parts for op in dsl.leaves(p))
    ranked = sorted(
        macros,
        key=lambda m: (
            len(dsl.leaves(m)),
            1 if dsl.cross_lineage([m]) else 0,
            macro_stats.get(macro_key(m), {}).get("credit", 0.0),
            macro_key(m),
        ),
        reverse=True,
    )
    ranked_leaves = [(m, dsl.leaves(m)) for m in ranked]
    out = []
    i = 0
    n = len(flat)
    while i < n:
        matched = None
        for m, m_leaves in ranked_leaves:
            L = len(m_leaves)
            if L < n and i + L <= n and flat[i:i + L] == m_leaves:
                matched = (copy.deepcopy(m), L)
                break
        if matched is not None:
            out.append(matched[0])
            i += matched[1]
        else:
            out.append(flat[i])
            i += 1
    return out


def _refactor_corpus(g):
    if not g["corpus"] or not g["macros"]:
        return
    g["corpus"] = [_refactor_trace(t, g["macros"], g["macro_stats"]) for t in g["corpus"]]


def merge_library(dest_grammar, src_grammar, *, send_outbox=False, prune=False):
    """Merge validated macros from src_grammar into dest_grammar preserving provenance & MDL stats."""
    added = 0
    for tree in src_grammar["macros"]:
        key = macro_key(tree)
        st = src_grammar.get("macro_stats", {}).get(key, {})
        mdl = st.get("mdl", 1.0)
        if add_macro(dest_grammar, tree, mdl_gain=mdl, origin_op=st.get("origin_op", "bequest"), send_outbox=send_outbox):
            dst_st = dest_grammar["macro_stats"].get(key)
            if dst_st is not None and st:
                dst_st["credit"] = max(dst_st["credit"], st.get("credit", 0.0))
                dst_st["uses"] = max(dst_st["uses"], st.get("uses", 0))
            added += 1
    if prune:
        while len(dest_grammar["macros"]) > SOFT_MACRO_CAP:
            if _apply_utility_prune(dest_grammar) == 0:
                break
    return added


def _stitch_candidates(corpus_parts, node_line, num_macros, allowed_ops):
    """Extract candidate subtrees from solved traces via enabled discrete meta-operators."""
    seen_flat = set()
    cands = []

    def emit(subparts, op_name):
        if len(subparts) < 2 or len(subparts) > 6:
            return
        flat = tuple(op for p in subparts for op in dsl.leaves(p))
        if len(flat) < 2 or len(flat) > 18 or flat in seen_flat:
            return
        delta_dl, occ = corpus_mdl_gain(corpus_parts, subparts, num_macros)
        if delta_dl <= 0:
            return
        seen_flat.add(flat)
        tree = {"line": list(node_line), "parts": copy.deepcopy(list(subparts))}
        cands.append((op_name, delta_dl, occ, tree))

    for trace in corpus_parts:
        n = len(trace)
        if "cross_lineage_splice" in allowed_ops:
            for length in range(2, min(7, n + 1)):
                for i in range(n - length + 1):
                    sub = trace[i:i + length]
                    if dsl.cross_lineage(sub):
                        emit(sub, "cross_lineage_splice")
        if "goal_bridge_abstract" in allowed_ops:
            # Extract clean complete suffix tails after an existing macro (prevents truncated prefix bloat)
            for i, tok in enumerate(trace):
                if isinstance(tok, dict) and i + 2 <= n:
                    tail = trace[i + 1:]
                    if 2 <= len(tail) <= 6:
                        emit(tail, "goal_bridge_abstract")
        if "trigram_compress" in allowed_ops:
            for length in (3, 4, 5):
                for i in range(n - length + 1):
                    sub = trace[i:i + length]
                    # Avoid gluing a macro onto an unfinished partial tail (allow pure primitive chunks or full traces)
                    if all(isinstance(p, str) for p in sub) or (i == 0 and i + length == n):
                        emit(sub, "trigram_compress")
        if "bigram_compress" in allowed_ops:
            for i in range(n - 1):
                sub = trace[i:i + 2]
                # Allow 2-primitive idioms or [macro, single_op] / [macro, macro] full compositions
                if all(isinstance(p, str) for p in sub) or (i == 0 and isinstance(sub[0], dict)):
                    emit(sub, "bigram_compress")
    return cands


def _used_macro_keys(parts):
    keys = set()
    for p in parts:
        if isinstance(p, dict):
            keys.add(macro_key(p))
            keys |= _used_macro_keys(p["parts"])
    return keys


def _update_delayed_credit(g, solved):
    mp = g["meta_policy"]
    used_keys = _used_macro_keys(solved["parts"]) if solved else set()
    props = solved["costs"]["proposals"] if solved else dsl.LIMITS["proposals"]
    for k in used_keys:
        if k in g["macro_stats"]:
            g["macro_stats"][k]["uses"] += 1
            g["macro_stats"][k]["credit"] += 1.0

    still_pending = []
    for entry in mp["pending_credits"]:
        entry["trials_left"] -= 1
        if entry["key"] in used_keys:
            entry["hits"] += 1
            # Positive credit when macro solves downstream trial with lower proposal cost
            saving = (entry["baseline_props"] - props) / max(1, dsl.LIMITS["proposals"])
            entry["reward_sum"] += 1.0 + max(0.0, saving)
        if entry["trials_left"] <= 0:
            op = entry["op"]
            cr = mp["credits"][op]
            cr["attempts"] += 1
            if entry["hits"] > 0:
                cr["uses"] += entry["hits"]
                net = entry["reward_sum"]
            else:
                # Bloat penalty when promoted macro sat unused over W_CREDIT downstream trials
                net = -0.35
            cr["reward"] += net
            mp["weights"][op] = max(-2.0, min(3.0, mp["weights"][op] + 0.25 * net))
            mp["generation"] += 1
        else:
            still_pending.append(entry)
    mp["pending_credits"] = still_pending


_SUBSYSTEM_MARKERS = ("replenish", "emit", "vote", "verify_frame", "commit_coop", "mature")


def _apply_utility_prune(g):
    """Prune redundant or stale unused macros above SOFT_MACRO_CAP while protecting subsystem coverage."""
    mp = g["meta_policy"]
    if len(g["macros"]) <= SOFT_MACRO_CAP:
        return 0
    pending_keys = {e["key"] for e in mp["pending_credits"]}
    all_leaves = [(i, dsl.leaves(m)) for i, m in enumerate(g["macros"])]
    marker_counts = {
        mk: sum(1 for _, lv in all_leaves if mk in lv)
        for mk in _SUBSYSTEM_MARKERS
    }
    removable = []
    for i, m in enumerate(g["macros"]):
        key = macro_key(m)
        if key in pending_keys:
            continue
        st = g["macro_stats"].get(key, {})
        m_leaves = dsl.leaves(m)
        unique_coverage = sum(1 for mk in _SUBSYSTEM_MARKERS if mk in m_leaves and marker_counts[mk] == 1)
        subsumed = 0
        for j, other_leaves in all_leaves:
            if j == i:
                continue
            if len(other_leaves) > len(m_leaves):
                L = len(m_leaves)
                if any(other_leaves[k:k + L] == m_leaves for k in range(len(other_leaves) - L + 1)):
                    subsumed = 1
                    break
            elif len(other_leaves) == len(m_leaves) and sorted(other_leaves) == sorted(m_leaves):
                # Commuting duplicate permutation of an existing macro (prefer keeping higher-credit/earlier)
                other_st = g["macro_stats"].get(macro_key(g["macros"][j]), {})
                if (other_st.get("credit", 0.0), -j) > (st.get("credit", 0.0), -i):
                    subsumed = 1
                    break
        cross_bonus = 1 if dsl.cross_lineage([m]) else 0
        removable.append((
            unique_coverage,
            -subsumed,
            cross_bonus,
            st.get("uses", 0),
            st.get("credit", 0.0),
            st.get("mdl", 0.0),
            len(m_leaves),
            i,
            key,
        ))
    if not removable:
        return 0
    removable.sort()
    _, _, _, uses, _, _, _, idx, key = removable[0]
    if uses == 0 or len(g["macros"]) > SOFT_MACRO_CAP:
        g["macros"].pop(idx)
        g["macro_stats"].pop(key, None)
        mp["prune_count"] += 1
        mp["weights"]["utility_prune"] = max(-2.0, min(3.0, mp["weights"]["utility_prune"] + 0.15))
        return 1
    return 0


def learn(node, probe, goal, treatment, tick):
    g = node["grammar"]
    out = dsl.search(probe, g["macros"], goal, repair=treatment != "no_repair_primitives")
    g["trials"] += 1

    if goal in ("relay", "repair") and out["word"]:
        key = " ".join(out["word"])
        score = g["wire_scores"].setdefault(key, [0, 0])
        score[0] += round(out["quality"] * probe["n"])
        score[1] += probe["n"]

    solved = out["first"]
    if treatment == "scalar_meta_E":
        previous = g["pending"]
        if previous:
            q = dsl.scores(dsl.execute(probe, previous["word"]), probe, goal)[0]
            prediction = 1.0 / (1.0 + math.exp(-sum(a * b for a, b in zip(g["theta"], previous["features"]))))
            for j, f in enumerate(previous["features"]):
                g["theta"][j] = max(-2.0, min(2.0, g["theta"][j] + 0.15 * (q - prediction) * f))
        g["pending"] = None
    elif treatment not in ("fixed_meta_E", "flat_primitives_only"):
        _update_delayed_credit(g, solved)

    accepted = None
    if solved and treatment != "flat_primitives_only":
        word, parts = solved["word"], solved["parts"]
        key = " ".join(word)
        count = g["frequency"].get(key, 0) + 1
        g["frequency"][key] = count
        g["corpus"].append(copy.deepcopy(parts))
        g["corpus"] = g["corpus"][-CORPUS_MAX:]

        if treatment == "scalar_meta_E":
            cands = _stitch_candidates(
                g["corpus"], node["line"], len(g["macros"]),
                {"bigram_compress", "trigram_compress"},
            )
            if 2 <= len(parts) and len(word) <= 18:
                cands.append(("trace", float(len(parts) - 1) * count - len(parts), count, {"line": node["line"], "parts": parts}))
            for _, delta_dl, occ, cand_tree in sorted(cands, key=lambda r: (r[1], r[2]), reverse=True):
                cand_parts = cand_tree["parts"]
                cand_word = list(dsl.leaves(cand_tree))
                features = [min(occ / 4.0, 1.0), solved["quality"], -len(cand_parts) / 8.0]
                g["pending"] = {"word": cand_word, "features": features}
                margin = delta_dl + sum(a * b for a, b in zip(features, g["theta"]))
                if delta_dl > 0 and margin > 0:
                    if add_macro(g, cand_tree, mdl_gain=delta_dl, origin_op="scalar_meta_E"):
                        accepted = cand_tree
                        break
        elif treatment == "fixed_meta_E":
            cands = _stitch_candidates(
                g["corpus"], node["line"], len(g["macros"]),
                {"bigram_compress", "trigram_compress"},
            )
            # Static baseline also considers raw contiguous prefix/trace chunks without refactoring
            for trace in g["corpus"]:
                for length in (2, 3, 4, 5):
                    for i in range(len(trace) - length + 1):
                        sub = trace[i:i + length]
                        ddl, occ = corpus_mdl_gain(g["corpus"], sub, len(g["macros"]))
                        if ddl > 0:
                            cands.append(("static_stitch", ddl, occ, {"line": list(node["line"]), "parts": copy.deepcopy(list(sub))}))
            cands.sort(key=lambda r: (r[1], r[2], -len(dsl.leaves(r[3]))), reverse=True)
            for op_name, delta_dl, _, cand_tree in cands:
                if add_macro(g, cand_tree, mdl_gain=delta_dl, origin_op=op_name):
                    accepted = cand_tree
                    break
        else:
            # Structural meta-rule E_v (full_v2_1 and non-meta ablations)
            _refactor_corpus(g)
            mp = g["meta_policy"]
            existing_flats = {dsl.leaves(m) for m in g["macros"]}
            cands = _stitch_candidates(
                g["corpus"], node["line"], len(g["macros"]),
                {"bigram_compress", "trigram_compress", "cross_lineage_splice", "goal_bridge_abstract"},
            )
            scored = []
            for op_name, delta_dl, occ, cand_tree in cands:
                if dsl.leaves(cand_tree) in existing_flats:
                    continue
                if treatment == "random_macro":
                    cand_tree = dsl.randomized([cand_tree], (node["id"], tick, op_name))[0]
                bonus = mp["weights"].get(op_name, 0.0)
                if op_name == "goal_bridge_abstract":
                    bonus += 0.75
                if op_name == "cross_lineage_splice" and dsl.cross_lineage([cand_tree]):
                    bonus += 1.25
                scored.append((delta_dl + bonus, delta_dl, op_name, occ, cand_tree))
            scored.sort(key=lambda r: (r[0], r[1], r[3], -len(dsl.leaves(r[4]))), reverse=True)
            for _, delta_dl, op_name, _, cand_tree in scored:
                if add_macro(g, cand_tree, mdl_gain=delta_dl, origin_op=op_name):
                    accepted = cand_tree
                    mp["pending_credits"].append({
                        "key": macro_key(cand_tree),
                        "op": op_name,
                        "born": tick,
                        "baseline_props": solved["costs"]["proposals"],
                        "trials_left": W_CREDIT,
                        "hits": 0,
                        "reward_sum": 0.0,
                    })
                    _refactor_corpus(g)
                    break
            if mp["weights"].get("utility_prune", 0.0) >= -0.5:
                while len(g["macros"]) > SOFT_MACRO_CAP:
                    if _apply_utility_prune(g) == 0:
                        break

    return out, accepted
