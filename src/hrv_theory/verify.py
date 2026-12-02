"""Exact finite witnesses. Run with python -m src.hrv_theory.verify."""
import argparse
from fractions import Fraction as F
from itertools import product
import json
from pathlib import Path

import mpmath as mp
import sympy as s
from . import channel


def skew(n, entries):
    k = s.zeros(n)
    for i,j,v in entries:
        k[i,j], k[j,i] = v, -v
    return k


def cayley(k):
    ident = s.eye(k.rows)
    return (ident - k/2).inv() * (ident + k/2)


def projectors():
    n = 6
    k = skew(n, [(0,2,s.Rational(2,5)), (1,5,s.Rational(-1,7)), (0,1,s.Rational(1,9))])
    u = cayley(k)
    ps = [u[:,i]*u[:,i].T for i in range(n)]
    assert sum(ps, s.zeros(n)) == s.eye(n) and u.T*u == s.eye(n)
    for i,a in enumerate(ps):
        assert a == a.T and a.rank() == 1
        for j,b in enumerate(ps):
            assert a*b == (a if i == j else s.zeros(n))
    root, child = ps[0]+ps[1], ps[2]+ps[3]
    assert (root+child)**2 == root+child and child*(root+child) == child
    t = s.Symbol("h")
    step = cayley(t*k)
    assert step.diff(t).subs(t,0) == k
    assert (k*child-child*k).T == k*child-child*k
    versions = {"fluid": 0}
    records = []
    for idx,(op,inputs,outputs) in enumerate([
        ("birth", ["fluid"], ["fluid","a"]), ("fission",["a"],["a","b"]),
        ("fusion",["a","b"],["a","b","c"]), ("dissolve",["a","b","c"],["a","b"]),
        ("refuse",["a","b"],["a","b","d"])],1):
        old = [[v,versions[v]] for v in inputs]
        new = [[v,idx] for v in outputs]
        assert all(2*ver < 2*idx-1 for _,ver in old)
        for v in inputs:
            versions.pop(v)
        versions.update(new)
        records.append([op,old,new])
    return dict(rank=[p.rank() for p in ps], cayley_determinant=int(u.det()),
                nested_rank=(root+child).rank(), versioned_events=records)


def ledger():
    # Six orthonormal physical directions, including an initially blank coordinator.
    v = s.Matrix([s.Rational(i,12) for i in (1,2,3,4,5,0)])
    frame = s.eye(6)
    groups, reserve = {"fluid":set(range(6))}, {"fluid":s.Rational(1,2)}
    rows = []
    def record(op):
        coords = frame.T*v
        assert sorted(i for inds in groups.values() for i in inds) == list(range(6))
        own = {k:sum((coords[i]**2 for i in cols),s.S.Zero) for k,cols in groups.items()}
        assert all(x>=0 for x in reserve.values())
        e = sum(own.values())+sum(reserve.values())
        rows.append(dict(operation=op, total=str(e), own={k:str(x) for k,x in own.items()},
                         reserve={k:str(x) for k,x in reserve.items()}))
        assert e == v.dot(v)+sum(reserve.values()) and str(e) == rows[0]["total"]
    record("fluid")
    groups["a"] = {0,1,2,3}
    groups["fluid"] -= groups["a"]
    reserve.update(a=s.Rational(1,4),fluid=s.Rational(1,4))
    record("nucleate")
    groups["b"] = {2,3}
    groups["a"] -= groups["b"]
    reserve["b"] = s.Rational(1,8)
    reserve["a"] -= reserve["b"]
    record("fission")
    v = cayley(skew(6,[(1,3,s.Rational(1,3))]))*v
    record("lateral")
    frame = frame*cayley(skew(6,[(0,1,s.Rational(1,6)),(2,4,s.Rational(2,9))]))
    record("core_and_boundary")
    reserve["a"] -= s.Rational(1,32)
    reserve["b"] -= s.Rational(1,32)
    groups["fluid"].remove(5)
    groups["coordinator"] = {5}
    reserve["coordinator"] = s.S.Zero
    v += frame[:,5]/4
    record("pool_and_fund")
    groups["fluid"] |= groups.pop("coordinator")
    reserve["fluid"] += reserve.pop("coordinator")
    record("dissolve")
    return rows


def binary_step(x):
    bit, rem = divmod(2*x.numerator,x.denominator)
    return bit,F(rem,x.denominator)


def repeating(digits, start, base):
    prefix = sum((F(d,base**i) for i,d in enumerate(digits[:start],1)),F(0))
    loop = sum((F(d,base**i) for i,d in enumerate(digits[start:],1)),F(0))
    return prefix + loop/(base**start*(1-F(1, base**(len(digits)-start))))


def cantor_preimage(x,y):
    if not (0<=x<1 and 0<=y<1):
        raise ValueError("finite verifier uses half-open coordinates")
    seen, digits = {}, []
    while (x,y) not in seen:
        seen[x,y] = len(digits)
        a,x = binary_step(x)
        b,y = binary_step(y)
        digits.extend([2*a,2*b])
    return repeating(digits,seen[x,y],3)


def cantor_read(x):
    digits,seen = [],{}
    while x not in seen:
        seen[x] = len(digits)
        pair = []
        for _ in range(2):
            d = int(3*x)
            assert d in (0,2)
            pair.append(d//2)
            x = 3*x-d
        digits.append(pair)
    return tuple(repeating([pair[i] for pair in digits],seen[x],2) for i in (0,1))


def supply():
    images = []
    for rem, first, second in product([F(0),F(1,2)],repeat=3):
        mid = cantor_preimage(rem,second)
        seed = cantor_preimage(mid,first)
        mid2,phase1 = cantor_read(seed)
        rem2,phase2 = cantor_read(mid2)
        assert (rem2,phase1,phase2) == (rem,first,second)
        images.append(list(map(str,(seed,rem2,phase1,phase2))))
    end = 64
    reserve = F(1)
    for j in range(1,end+1):
        reserve -= F(1,j*(j+1))
    assert reserve == F(1,end+1)
    return dict(two_birth_fibres=images, chain_vertices=end, chain_depth_edges=end-1,
                remaining_reserve=str(reserve), finite_grid_unique=len({r[0] for r in images}))


def causal_return():
    rows = []
    for depth in (1,3,16,128):
        branches = []
        for sign in (-1,1):
            x = [F(0)]*depth+[F(sign,2)]
            before = []
            for j in reversed(range(depth)):
                before.append(x[0])
                x[j],x[j+1] = x[j+1],-x[j]
                assert sum(t*t for t in x) == F(1,4)
            assert all(t==0 for t in before)
            branches.append(x[0])
        rows.append(dict(depth=depth,first_difference=depth,separation=str(branches[1]-branches[0])))
    return rows


def genesis():
    x,y,z,a,omega = s.symbols("x y z a omega",real=True)
    v = s.Matrix([x,y,z])
    j = skew(3,[(0,1,-omega),(0,2,a*x*z),(1,2,a*y*z)])
    dx,dy,dz = j*v
    u = x*x+y*y
    assert s.expand(v.dot(j*v)) == 0
    assert s.simplify(2*x*dx+2*y*dy-2*a*z*z*u) == 0
    assert s.simplify(x*dy-y*dx-omega*u) == 0
    # Two unit-energy patches, common 3/4 threshold, omega=1, a=1/2.
    events, checks = [], []
    for name,start in [("v0",mp.mpf(1)/4),("v1",mp.mpf(1)/10)]:
        crossing = mp.log(3*(1-start)/start)
        def orbit(t):
            energy = 1/(1+(1/start-1)*mp.exp(-t))
            return [mp.sqrt(energy)*mp.cos(t),mp.sqrt(energy)*mp.sin(t),mp.sqrt(1-energy)]
        t = crossing + 1
        vec = orbit(t)
        deriv = [mp.diff(lambda tt: orbit(tt)[i], t) for i in range(3)]
        xx,yy,zz = vec
        rhs = [-yy+xx*zz**2/2,xx+yy*zz**2/2,-(xx**2+yy**2)*zz/2]
        defect = max(abs(l-r) for l,r in zip(deriv,rhs))
        assert defect < mp.mpf("1e-75") and xx*deriv[1]-yy*deriv[0] > mp.mpf(".75")
        checks.append(dict(vortex=name,crossing=mp.nstr(crossing,40),
                           birth=mp.nstr(t,40), ode_defect=mp.nstr(defect,6)))
        events.append([name,mp.nstr(t,40)])
    assert mp.mpf(events[0][1]) < mp.mpf(events[1][1])
    parents, reserves, ownership = {}, {}, {}
    topology = []
    for k,(name,t) in enumerate(events):
        parents[name] = None
        reserves[name] = F(1,8)
        ownership[name] = {3*k,3*k+1}
        topology.append(dict(at=t,operation="nucleate",roots=[v for v in parents if parents[v] is None]))
    pooled = sum(reserves.values())
    coordinator = s.sqrt(s.Rational(pooled.numerator,pooled.denominator))
    assert coordinator==s.Rational(1,2)
    for n in list(parents):
        parents[n] = "super"
        reserves[n] = 0
    parents["super"] = None
    ownership["super"] = {6}
    nested = set.union(*ownership.values())
    assert ownership["v0"] < nested and len(nested)==sum(map(len,ownership.values()))
    topology.append(dict(at=mp.nstr(mp.mpf(events[-1][1])+1,40),operation="integrate",
                         roots=[v for v in parents if parents[v] is None]))
    assert 2*(1+F(1,8)) == 2 + coordinator**2
    return dict(initial_vortices=[],threshold="3/4",dwell="1",patches=checks,
                final_parents=parents,pooled_norm=str(pooled),total="9/4",topology=topology)


def run():
    with mp.workdps(90):
        return {f"HRV-T{i}":fn() for i,fn in enumerate(
            [projectors,ledger,supply,causal_return,channel.run,genesis],1)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out",default="results/hrv_part1_theorems.json")
    dest = Path(parser.parse_args().out)
    dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_text(json.dumps(run(),sort_keys=True,indent=2,default=int)+"\n")

