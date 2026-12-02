"""Independent arithmetic, lineage, intervention, DSL-search and reachability audit.

Only the final full-state replay imports the production simulator. All tests of saved
observations and all finite program searches below use a second implementation.
"""
import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction
import hashlib
import json
import math
from pathlib import Path
import random

import mpmath as mp
import numpy as np


def sha(x):
    return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(",",":"),allow_nan=False).encode()).hexdigest()


def require(ok,message):
    if not ok:
        raise ValueError(message)


def near(a,b):
    return math.isclose(a,b,rel_tol=2.e-8,abs_tol=1.e-11)


def check_theory(t):
    p1,p2,p3,p4,p5,p6=[t[f"HRV-T{i}"] for i in range(1,7)]
    require(p1["nested_rank"]==4 and p1["cayley_determinant"]==1,"projector ranks")
    versions={}
    for step,(_,inputs,outputs) in enumerate(p1["versioned_events"],1):
        for name,version in inputs:
            require(versions.pop(name,0)==version and version<step,"theory lineage")
        versions.update(outputs)
    for row in p2:
        own=sum(map(Fraction,row["own"].values()))
        reserved=sum(map(Fraction,row["reserve"].values()))
        require(own+reserved==Fraction(127,144)==Fraction(row["total"]),"rational ledger")
    require(len({r[0] for r in p3["two_birth_fibres"]})==8 and
            Fraction(p3["remaining_reserve"])==Fraction(1,65),"Cantor witnesses")
    require(all(r["depth"]==r["first_difference"] and Fraction(r["separation"])==1 for r in p4),"locality")
    for row in p5["tree"]:
        p=Fraction(row["p"])
        require(Fraction(row["derivative"])==3*(1-2*p)/2,"threshold derivative")
    with mp.workdps(80):
        for c in p5["certificates"]:
            p,alpha=mp.mpf(c["p"]),mp.mpf(c["barrier"])
            r=p+(1-2*p)*alpha
            gap=alpha-(r**3+3*r*r*(1-r))
            upper=c["depth"]*mp.exp(-2*c["width"]*gap**2)
            require(0<upper<=mp.mpf(c["delta"]) and abs(upper-mp.mpf(c["error_upper"]))<mp.mpf("1e-40"),"tail")
            require(c["ticks"]==4*c["depth"]*math.ceil(c["width"]/c["lanes"])+c["width"]+1,"clock")
        for row in p5["count_kernel"]:
            # Build rows by coefficient recurrence, then exponentiate the Markov operator.
            w=row["width"]
            kernel=mp.matrix(w+1)
            for i in range(w+1):
                z=mp.mpf(".1")+mp.mpf(".8")*i/w
                f=1-(1-z)**3-3*z*(1-z)**2
                coeff=(1-f)**w
                for j in range(w+1):
                    kernel[i,j]=coeff
                    coeff=coeff*(w-j)*f/((j+1)*(1-f))
            dist=(kernel**row["depth"])[0,:]
            require(abs(sum(dist[j] for j in range(w//2+1,w+1))-mp.mpf(row["error"]))<mp.mpf("1e-48"),"count kernel")
    s=p5["schedule"]
    require(Fraction(s["waiting"])+Fraction(s["peak_active"])+Fraction(s["minimum_reserve"])==2,"spotlight reserve")
    require(p6["initial_vortices"]==[] and p6["topology"][-1]["roots"]==["super"] and
            p6["final_parents"]["v0"]=="super" and near(float(p6["patches"][0]["birth"]),1+math.log(9)),
            "genesis")


NAMES=("home","send","focus","repeat","vote","couple","bud")
PRICES=dict(zip(NAMES,(1,1,1,3,1,2,2)))
TARGETS={"maintenance":[0],"relay":[1],"repair":[1],"cooperation":[5],"fission":[6],"joint":[0,1,5,6]}
DEPTH={"maintenance":1,"relay":2,"repair":2,"cooperation":3,"fission":4,"joint":4}


def flatten(expr):
    if isinstance(expr,str):
        return (expr,)
    return tuple(x for node in expr["parts"] for x in flatten(node))


def interpret(s,program,cell=None):
    z=list(s["init"] if cell is None else cell)
    errors=s["noise"]
    for op in program:
        if op=="home":
            z[0]=s["source"]
        elif op=="send":
            z[1]=z[2]=z[0]^errors[0]
        elif op=="focus":
            z[7]=(1<<s["n"])-1
        elif op=="repeat":
            z[2]=z[0]^errors[0]
            for j in (1,2):
                old=z[2+j]
                z[2+j]=old^((old^z[0]^errors[j])&z[7])
        elif op=="vote":
            z[1]=(z[2]&z[3])|(z[4]&(z[2]|z[3]))
        elif op=="couple":
            z[5]=z[1]
        elif op=="bud":
            z[6]=z[5]
        else:
            raise ValueError(op)
    return z


def rating(probe,state,goal):
    match=[1-(v^probe["source"]).bit_count()/probe["n"] for v in state]
    score=min(match[k] for k in TARGETS[goal])
    guide=sum(match[k] for k in [0,1,5,6][:DEPTH[goal]])+sum(match[2:5])/8
    return score,guide


def reference_search(probe,entries,goal,allow_repair,limits,threshold):
    tokens=[o for o in NAMES if allow_repair or o not in ("focus","repeat","vote")]+entries
    random.Random(int(sha([probe["salt"],goal,"proposal ordering"])[:16],16)).shuffle(tokens)
    tokens=[(e,flatten(e)) for e in tokens]
    frontier=[((),[],probe["init"])]
    budgets={k:0 for k in limits}
    visited={()}
    winner=rating(probe,probe["init"],goal)
    word=()
    first=None
    for _ in range(8):
        candidates=[]
        for prefix,expr,state in frontier:
            for token,ops in tokens:
                full=prefix+ops
                if full in visited:
                    continue
                visited.add(full)
                cost=dict(primitive=len(ops),steps=len(ops),proposals=1,energy=sum(PRICES[o] for o in ops))
                used={k:budgets[k]+cost[k] for k in limits}
                if any(used[k]>limits[k] for k in used):
                    continue
                budgets=used
                cell=interpret(probe,ops,state)
                score=rating(probe,cell,goal)
                tree=expr+[token]
                if score>winner or (score==winner and len(full)<len(word)):
                    word,winner=full,score
                if first is None and score[0]>=threshold:
                    first=dict(word=list(full),quality=score[0],parts=tree,costs=budgets.copy())
                candidates.append((full,tree,cell,score))
        if not candidates or budgets["proposals"]==limits["proposals"]:
            break
        candidates.sort(key=lambda c:(-c[3][0],-c[3][1],len(c[0])))
        frontier=[c[:3] for c in candidates[:3]]
    return list(word),winner[0],first,budgets


def verified_lib(lib,bank,arm,limits,thresholds):
    hits=Counter()
    compound=set()
    children=bank["children"]
    require(len(lib["cells"])==len(children)*len(TARGETS),"cell coverage")
    ids=set()
    for c in lib["cells"]:
        goal,i=c["goal"],c["child_index"]
        ids.add((goal,i))
        probe=children[i]["probe"]
        result=reference_search(probe,lib["macros"],goal,arm!="no_repair_primitives",limits,thresholds[goal])
        require(result==(c["best"],c["quality"],c["first"],c["costs"]),"independent search mismatch")
        if c["first"]:
            hits[goal]+=1
        w=c["compound"]
        if w:
            word=w["word"]
            require(rating(probe,interpret(probe,word),goal)[0]>=thresholds[goal],"compound endpoint")
            (a,b,l),(x,y,r)=w["spans"]
            require((b<=x or y<=a) and l[:len(r)]!=r and r[:len(l)]!=l,"distinct disjoint lineages")
            q=[rating(probe,interpret(probe,word[:i]+word[j:]),goal)[0] for i,j in ((a,b),(x,y))]
            require(q==w["knockouts"] and max(q)<thresholds[goal],"knockout witness")
            compound.add(goal)
    caps={g for g,n in hits.items() if n==len(children)}
    require(len(ids)==len(lib["cells"]) and set(lib["caps"])==caps and set(lib["cross"])==caps&compound,"capability sets")
    for b,snap in zip(lib["offspring"],children,strict=True):
        require(b["prebirth"]==snap["prebirth"] and b["child"]==snap["child"] and len(b["trajectory"])==5,"birth fork")
        require(near(b["per_energy_unit"]*limits["energy"],b["trajectory"][0][1]),"child energy scale")


def contrast(e,old,new,flat,rnd):
    a,b=set(old["caps"]),set(new["caps"])
    added,lost=b-a,a-b
    cross=added&set(new["cross"])-set(flat["caps"])-set(rnd["caps"])
    instance=[[x["child_index"],x["goal"]] for x,y in zip(old["cells"],new["cells"],strict=True) if x["first"] and not y["first"]]
    expected=dict(lost=sorted(lost),added=sorted(added),strict=bool(added and not lost),retained=not lost,
                  exclusive_cross=sorted(cross),instance_losses=instance,qualified=bool(cross and not lost and not instance))
    require(e==expected,"set intervention")


def model_bits(x,y):
    cut=len(y)//2
    X=np.column_stack([np.ones(len(y)),x])
    sol=np.linalg.lstsq(X[:cut],y[:cut],rcond=1.e-8)[0]
    err=y-X@sol
    sd=np.maximum(.025,np.sqrt(np.mean(err[:cut]**2,axis=0)))
    return float(np.sum(np.log2(sd*np.sqrt(2*math.pi)/.025)+(err[cut:]/sd)**2/(2*math.log(2))))+sol.size*math.log2(cut)/2


def check_pair(e,arm):
    s=np.array(e["series"])
    cov=np.cov(s.T)
    eff=float(np.trace(cov)**2/np.trace(cov@cov))
    coh=abs(cov[0,1])/np.sqrt(max(1.e-30,cov[0,0]*cov[1,1]))
    sep=sum(model_bits(s[:-1,i],s[1:,i]) for i in range(2))
    union=model_bits(s[:-1],s[1:])+sum(e["overhead"].values())
    require(all(near(a,e[k]) for a,k in [(eff,"d_eff"),(coh,"coherence"),(sep,"separate_bits"),(union,"integrated_bits"),(sep-union,"delta_L")]),"MDL or diversity")
    r=e["trajectories"]
    qs={}
    repair={}
    ref=np.array(e["reference"])
    for key in ("on","off"):
        m=np.array(r["clean_"+key])
        v=np.array(r["injured_"+key])-m
        qs[key]=-np.mean(((m[1:]-ref)/np.maximum(.005,ref))**2)
        repair[key]=1-np.linalg.norm(v[-1])/max(1.e-12,np.linalg.norm(v[0]))
        require(near(qs[key],e["q_"+key]) and near(repair[key],e["repair_"+key]),"clamp or repair")
    require(all(r[s+"_on"][0]==r[s+"_off"][0] for s in ("clean","injured")),"different clamp starts")
    flags=[eff>1.12 and coh<.97,sep>union,qs["on"]-qs["off"]>1.e-5,repair["on"]>repair["off"]]
    accept=all(flags)
    if arm=="corr_only_fusion":
        accept=coh>.65
    if arm in ("top_down_only","fixed_hierarchy"):
        accept=False
    require(flags==e["criteria"] and accept==e["accepted"],"ETI rule")


def verify_run(r,bank,bounds,th):
    arm=r["arm"]
    require(r["bank_sha256"]==sha(bank),"bank identity")
    require(max(r["maxima"].values())<=1.e-13,"invariant tolerance")
    versions={-1:0}
    for i,e in enumerate(r["events"],1):
        require(e["seq"]==i,"event sequence")
        for owner,ver in e["inputs"]:
            require(versions.pop(owner)==ver and ver<i,"consumed version")
        for owner,ver in e["outputs"]:
            require(ver==i and owner not in versions,"duplicate version")
            versions[owner]=ver
        if arm=="fixed_hierarchy":
            require(e["t"]<=32,"fixed topology changed")
    for row in r["observations"]+r["events"]:
        balances=row["balances"]
        total=math.fsum(sum(b[1:]) for b in balances)
        require(abs(total-r["E0"])<=1.e-13 and min(min(b[1:]) for b in balances)>=0,"negative reserve or norm error")
    for e in r["eti"]:
        check_pair(e,arm)
    for a in r["axes"]:
        flags=[min(a["persistence"])>.65,a["utility"]>.005,a["reserve"]>=.001,
               sum(v>0 for v in a["cross_child"].values())>=2,a["base_bits"]>a["extended_bits"]]
        accept=flags[2] if arm in ("cov_only_U","random_axis_U") else all(flags) and arm!="fixed_U"
        require(flags==a["criteria"] and accept==a["accepted"],"receptor gate")
    for k in ("receptor","base_receptor"):
        u=r[k]
        require(u["child_correct"]==u["n"]-(int(u["emitted"])^int(u["truth"])).bit_count(),"receptor fitness")
    libs=r["libraries"]
    for key,lib in libs.items():
        require(sha([lib["macros"],arm!="no_repair_primitives"])==key,"grammar identity")
        verified_lib(lib,bank,arm,bounds,th)
    for a,b,e in zip(r["epochs"],r["epochs"][1:],r["transitions"]):
        contrast(e,libs[a["actual"]],libs[b["actual"]],libs[r["flat"]],libs[b["random"]])
        require([len(flatten(m)) for m in libs[b["actual"]]["macros"]]==[len(flatten(m)) for m in libs[b["random"]]["macros"]],"matched random arities")
    for e in r["transfer"]:
        contrast(e["effect"],libs[e["before"]],libs[e["after"]],libs[r["flat"]],libs[e["random"]])
    require(len(r["transfer"])==sum(m["changed"] for m in r["messages"]),"transfer event count")
    for row in r["channel"]["rows"]:
        rng=random.Random(int(sha([r["seed"],"noisy return",row["depth"]])[:16],16))
        n=row["n"]
        src=rng.getrandbits(n)
        value=src
        routers=r["channel"]["routers"] or [["home","send"]]
        for i in range(row["depth"]):
            noise=[sum((rng.random()<.1)<<j for j in range(n)) for _ in range(3)]
            value=interpret(dict(n=n,source=value,init=[0]*8,noise=noise),routers[i%len(routers)])[1]
        require((src,value,n-(src^value).bit_count())==(int(row["source"]),int(row["returned"]),row["hits"]),"channel replay")


def replay(job):
    from .world import World
    seed,arm,step=job
    return sha(World(seed,arm).run(step).state())


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dir",type=Path,default=Path("results"))
    parser.add_argument("--workers",type=int,default=8)
    args=parser.parse_args()
    def read(name):
        return json.loads((args.dir/name).read_bytes())
    check_theory(read("hrv_part1_theorems.json"))
    data=read("hrv_part2_ablations.json")
    gate=read("hrv_resume_gate.json")
    require(gate==data["gate"] and gate["whole"]==gate["resumed"] and gate["byte_equal"],"resume evidence")
    runs=data["runs"]
    require(len(data["seeds"])>=8 and len(data["arms"])==15 and len(runs)==len(data["seeds"])*15 and
            {(r["seed"],r["arm"]) for r in runs}=={(s,a) for s in data["seeds"] for a in data["arms"]},"matrix coverage")
    for bank in data["bank"]:
        require(all(sha(s)==key for key,s in bank["worlds"].items()),"prebirth world checksum")
    for r in runs:
        verify_run(r,data["bank"][r["seed"]],data["budget"],data["thresholds"])
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        for ref,got in zip(runs,pool.map(replay,[(r["seed"],r["arm"],r["end"]) for r in runs]),strict=True):
            require(ref["state_sha256"]==got,f"full-state replay {ref['seed']} {ref['arm']}")
    summary=dict(theorems=6,runs=len(runs),deterministic_state_replays=len(runs),
                 prebirth_snapshots=sum(len(b["worlds"]) for b in data["bank"]),
                 frozen_searches=sum(len(lib["cells"]) for r in runs for lib in r["libraries"].values()),
                 intervals=sum(len(r["transitions"]) for r in runs),eti_clamps=sum(len(r["eti"]) for r in runs),
                 receptor_decisions=sum(len(r["axes"]) for r in runs),
                 part1_sha256=hashlib.file_digest((args.dir/"hrv_part1_theorems.json").open("rb"),"sha256").hexdigest(),
                 part2_sha256=hashlib.file_digest((args.dir/"hrv_part2_ablations.json").open("rb"),"sha256").hexdigest())
    out=json.dumps(summary,sort_keys=True,indent=2)+"\n"
    (args.dir/"hrv_verification.json").write_text(out)
    print(out,end="")

if __name__=="__main__":
    main()

