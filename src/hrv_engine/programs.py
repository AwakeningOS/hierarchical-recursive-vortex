"""Typed Cell -> Cell programs, bit-parallel counterfactual children and budgeted search."""
import hashlib
import json
import math
import random

OPS = ("home", "send", "focus", "repeat", "vote", "couple", "bud")
REPAIR = {"focus", "repeat", "vote"}
GOALS = ("maintenance", "relay", "repair", "cooperation", "fission", "joint")
THRESHOLDS = dict(zip(GOALS,(.98,.86,.96,.86,.86,.96)))
LIMITS = {"proposals":72, "primitive":240, "steps":240, "energy":320}
ENERGY = dict(zip(OPS,(1,1,1,3,1,2,2)))


def digest(obj):
    return hashlib.sha256(json.dumps(obj,sort_keys=True,separators=(",",":"),allow_nan=False).encode()).hexdigest()


def keyed(*items):
    return random.Random(int(digest(items)[:16],16))


def make_probe(seed, context, p=.1, pairs=16):
    """Every source bit intervention shares its partner's receiver state and wire noise."""
    rng = keyed(seed,"wire tape")
    def duplicate_flags(flags):
        return sum((3 << (2*i)) for i,flag in enumerate(flags) if flag)
    allbits = (1 << (2*pairs))-1
    source = allbits//3
    init = [duplicate_flags([rng.random() < .5+.4*math.tanh(float(x)) for _ in range(pairs)])
            for x in (context*8)[:8]]
    init[7] = 0
    noise = [duplicate_flags([rng.random()<p for _ in range(pairs)]) for _ in range(3)]
    return {"n":2*pairs,"source":source,"init":init,"noise":noise,"salt":str(seed)}


def step(cell, op, probe):
    core, direct, a,b,c, peer,child,focus = cell
    if op == "home":
        core = probe["source"]
    elif op == "focus":
        focus = (1 << probe["n"])-1
    elif op == "send":
        a = direct = core ^ probe["noise"][0]
    elif op == "repeat":
        a = core ^ probe["noise"][0]
        b = (b & ~focus) | ((core ^ probe["noise"][1]) & focus)
        c = (c & ~focus) | ((core ^ probe["noise"][2]) & focus)
    elif op == "vote":
        direct = (a & b) | (a & c) | (b & c)
    elif op == "couple":
        peer = direct
    elif op == "bud":
        child = peer
    else:
        raise ValueError(op)
    return (core,direct,a,b,c,peer,child,focus)


def execute(probe, word):
    cell = tuple(probe["init"])
    for op in word:
        cell = step(cell,op,probe)
    return cell


def scores(cell, probe, goal):
    rates = [1-(cell[i]^probe["source"]).bit_count()/probe["n"] for i in (0,1,5,6)]
    objectives = {"maintenance":rates[:1],"relay":rates[1:2],"repair":rates[1:2],
                  "cooperation":rates[2:3],"fission":rates[3:4],"joint":rates}
    quality = min(objectives[goal])
    # Partial credit breaks ties when the endpoint needs several steps.
    path = {"maintenance":1,"relay":2,"repair":2,"cooperation":3,"fission":4,"joint":4}[goal]
    prepared = sum(1-(cell[i]^probe["source"]).bit_count()/probe["n"] for i in (2,3,4))
    guide = sum(rates[:path]) + prepared/8
    return quality,guide


def leaves(tree):
    if isinstance(tree,str):
        return (tree,)
    return tuple(op for part in tree["parts"] for op in leaves(part))


def genealogy(tree):
    if isinstance(tree,str):
        return []
    return [tree["line"]] + [v for part in tree["parts"] for v in genealogy(part)]


def cross_lineage(parts):
    lines = [tuple(line) for part in parts for line in genealogy(part)]
    return any(a[:len(b)]!=b and b[:len(a)]!=a for i,a in enumerate(lines) for b in lines[i+1:])


def compound_intervention(parts,probe,goal):
    """Delete disjoint learned subexpressions in the candidate's expanded trace."""
    spans = []
    def visit(tree,at):
        if isinstance(tree,str):
            return at+1
        start = at
        for child in tree["parts"]:
            at = visit(child,at)
        spans.append((start,at,tree["line"]))
        return at
    word = tuple(op for part in parts for op in leaves(part))
    end = 0
    for part in parts:
        end = visit(part,end)
    for i,(a,b,line) in enumerate(spans):
        for c,d,other in spans[i+1:]:
            if not (b<=c or d<=a) or line[:len(other)]==other or other[:len(line)]==line:
                continue
            q = [scores(execute(probe,word[:l]+word[r:]),probe,goal)[0] for l,r in ((a,b),(c,d))]
            if max(q)<THRESHOLDS[goal]:
                return dict(word=list(word),parts=parts,spans=[[a,b,line],[c,d,other]],knockouts=q)
    return None


def search(probe, macros, goal, *, repair=True, limits=None):
    limits = LIMITS if limits is None else limits
    ops = list(OPS if repair else (op for op in OPS if op not in REPAIR))
    entries = [(op,(op,)) for op in ops] + [(m,leaves(m)) for m in macros]
    rng = keyed(probe["salt"],goal,"proposal ordering")
    rng.shuffle(entries)
    used = dict.fromkeys(LIMITS,0)
    start = tuple(probe["init"])
    frontier = [((),[],start)]
    best = (scores(start,probe,goal), (), [])
    seen = {()}
    first = None
    composite = None
    for _ in range(8):
        next_layer = []
        for prefix,parts,cell in frontier:
            for token,word in entries:
                flat = prefix+word
                if flat in seen:
                    continue
                seen.add(flat)
                # Each cached prefix state is shared across all grammars. Macro bodies
                # pay every primitive action, simulation advance and register energy.
                cost = dict(proposals=1,primitive=len(word),steps=len(word),
                            energy=sum(ENERGY[op] for op in word))
                if any(used[k]+v>limits[k] for k,v in cost.items()):
                    continue
                for k,v in cost.items():
                    used[k] += v
                updated = cell
                for op in word:
                    updated = step(updated,op,probe)
                sc = scores(updated,probe,goal)
                expr = parts+[token]
                if sc > best[0] or (sc==best[0] and len(flat)<len(best[1])):
                    best = (sc,flat,expr)
                if sc[0]>=THRESHOLDS[goal] and first is None:
                    first = dict(costs=used.copy(), word=list(flat), parts=expr, quality=sc[0])
                if sc[0]>=THRESHOLDS[goal] and composite is None and cross_lineage(expr):
                    composite = expr
                next_layer.append((sc,flat,expr,updated))
        if not next_layer or used["proposals"]>=limits["proposals"]:
            break
        next_layer.sort(key=lambda item:(item[0],-len(item[1])),reverse=True)
        frontier = [(word,expr,state) for _,word,expr,state in next_layer[:3]]
    return dict(quality=best[0][0],word=list(best[1]),parts=best[2],first=first,
                composite=composite,costs=used)


def randomized(macros, seed):
    """A bijection of the common Cell -> Cell alphabet preserves counts and tree arities."""
    perm = list(OPS)
    keyed(seed,"matched random alphabet").shuffle(perm)
    mapping = dict(zip(OPS,perm))
    def subst(tree):
        if isinstance(tree,str):
            return mapping[tree]
        return {"line":tree["line"],"parts":[subst(x) for x in tree["parts"]]}
    return [subst(m) for m in macros]


def new_grammar():
    return {"macros":[],"frequency":{},"theta":[0.,0.,0.],"pending":None,
            "trials":0,"wire_scores":{},"outbox":[]}


def wire_word(grammar):
    if not grammar["wire_scores"]:
        return ["home","send"]
    def value(row):
        word,(good,n) = row
        return ((good+1)/(n+2) - .001*len(word.split()), n)
    return max(sorted(grammar["wire_scores"].items()),key=value)[0].split()


def add_macro(g, tree):
    flat = leaves(tree)
    if any(leaves(m)==flat for m in g["macros"]):
        return False
    if len(g["macros"])>=20:
        weakest = min(range(len(g["macros"])),key=lambda i:g["frequency"].get(" ".join(leaves(g["macros"][i])),0))
        g["macros"].pop(weakest)
    g["macros"].append(tree)
    g["outbox"].append(tree)
    return True


def learn(node, probe, goal, treatment, tick):
    g = node["grammar"]
    out = search(probe,g["macros"],goal,repair=treatment!="no_repair_primitives")
    g["trials"] += 1
    if goal in ("relay","repair") and out["word"]:
        key = " ".join(out["word"])
        score = g["wire_scores"].setdefault(key,[0,0])
        score[0] += round(out["quality"]*probe["n"])
        score[1] += probe["n"]
    previous = g["pending"]
    if previous and treatment!="fixed_meta_E":
        # The previous proposal predicts usefulness on a future, different encounter.
        q = scores(execute(probe,previous["word"]),probe,goal)[0]
        prediction = 1/(1+math.exp(-sum(a*b for a,b in zip(g["theta"],previous["features"]))))
        for j,f in enumerate(previous["features"]):
            g["theta"][j] = max(-2.,min(2.,g["theta"][j]+.15*(q-prediction)*f))
    g["pending"] = None
    accepted = None
    solved = out["first"]
    if solved:
        word, parts = solved["word"],solved["parts"]
        key = " ".join(word)
        count = g["frequency"].get(key,0)+1
        g["frequency"][key] = count
        if 2<=len(parts) and len(word)<=16:
            features = [min(count/4,1.),solved["quality"],-len(parts)/8]
            g["pending"] = {"word":word,"features":features}
            saved = (len(parts)-1)*count - len(parts)-1
            margin = saved + sum(a*b for a,b in zip(features,g["theta"]))
            if count>=2 and margin>0 and treatment!="flat_primitives_only":
                tree = {"line":node["line"],"parts":parts}
                if treatment=="random_macro":
                    tree = randomized([tree],(node["id"],tick))[0]
                if add_macro(g,tree):
                    accepted = tree
    return out,accepted


def transmit(word, source, n, noise, initial=0):
    mask = (1<<n)-1
    probe = {"source":source,"n":n,"noise":noise,"init":[initial & mask]*7+[0]}
    return execute(probe,word)[1]


def encode(tree):
    word = leaves(tree)
    value = 0
    for op in word:
        value = (value<<3) | OPS.index(op)
    return value,3*len(word)

