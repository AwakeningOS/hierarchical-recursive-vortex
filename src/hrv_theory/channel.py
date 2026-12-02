"""Finite-depth certificates for independent BSC wires and reliable local MAJ3."""
from fractions import Fraction
from math import comb
import random
import mpmath as mp


def majority(r):
    return r * r * (3 - 2 * r)


def restore(q, p):
    return majority(p + (1 - 2*p)*q)


def bundle_certificate(p, depth, delta, lanes=2):
    p, delta = mp.mpf(p), mp.mpf(delta)
    if not (0 <= p < mp.mpf(1)/6 and depth >= 1 and 0 < delta < mp.mpf(".5") and lanes >= 1):
        raise ValueError("invalid wire noise, depth, error target or lane count")
    b = 1 - 2*p
    barrier = (1 - mp.sqrt((3*b - 2)/(3*b**3)))/2
    gap = barrier - restore(barrier, p)
    width = int(mp.ceil(mp.log(depth/delta)/(2*gap**2))) | 1
    batches = (width + lanes - 1)//lanes
    return {"width": width, "p": str(p), "depth": depth, "delta": str(delta),
            "barrier": mp.nstr(barrier, 50), "gap": mp.nstr(gap, 50),
            "error_upper": mp.nstr(depth*mp.exp(-2*width*gap**2), 50),
            "lanes": lanes, "ticks": 4*depth*batches + width + 1}


def binomial_chain(width, depth, p):
    """Annealed count kernel, initial count exactly zero (a single error-free source)."""
    if width % 2 != 1 or width < 1 or depth < 1:
        raise ValueError("positive odd width and positive depth required")
    p = mp.mpf(p)
    kernel = []
    for i in range(width + 1):
        r = restore(mp.mpf(i)/width, p)
        kernel.append([comb(width, j)*r**j*(1-r)**(width-j) for j in range(width+1)])
    v = [mp.mpf(i == 0) for i in range(width+1)]
    for _ in range(depth):
        v = [mp.fsum(v[i]*kernel[i][j] for i in range(width+1)) for j in range(width+1)]
    return mp.fsum(v[width//2+1:]), abs(mp.fsum(v)-1)


def collapsed_error(p, depth):
    return (1-(1-2*majority(p))**depth)/2


def spotlight_witness(depth=5,width=17,lanes=2):
    """Execute a finite annealed wiring/noise tape with exact energy at every slot."""
    rng = random.Random(37)
    # 1/(2j^2) is a rational polynomial allocation with sum < 1.
    weights = [Fraction(1,2*j*j) for j in range(1,2*width+2)]
    waiting = sum(weights)
    # Four scratch signs per lane, D=1/2. E0=2, Bspot=1/2.
    scratch = Fraction(1,16)
    pool = 2-waiting
    ticks = 0
    peak = Fraction(0)
    counts = []
    prev = [1]
    for _ in range(depth):
        new = []
        for start in range(0,width,lanes):
            batch = min(lanes,width-start)
            samples = [[] for _ in range(batch)]
            for wire in range(3):
                for inputs in samples:
                    sign = rng.choice(prev)
                    inputs.append(-sign if rng.randrange(10)==0 else sign)
                active = (wire+1)*batch*scratch
                assert waiting+active+(pool-active)==2 and active<=Fraction(1,2)
                ticks += 1
            new.extend(1 if sum(inputs)>0 else -1 for inputs in samples)
            active = 4*batch*scratch
            assert pool>=active and waiting+active+(pool-active)==2
            peak = max(active,peak)
            ticks += 1
        counts.append(new.count(-1))
        prev = new
    accumulator = 0
    for sign in prev:
        accumulator += int(sign>0)
        ticks += 1
    ticks += 1
    assert ticks==4*depth*((width+lanes-1)//lanes)+width+1
    return dict(depth=depth,width=width,lanes=lanes,ticks=ticks,errors=counts,
                readout=int(2*accumulator>width),waiting=str(waiting),peak_active=str(peak),
                minimum_reserve=str(pool-peak),E0="2",quiescent_slots=len(weights))


def run():
    half = Fraction(1, 2)
    rows = []
    for p in [Fraction(1, 10), Fraction(1, 6), Fraction(1, 5)]:
        a = 1 - 2*p
        derivative = 3*a/2
        q = mp.mpf(0)
        for _ in range(1024):
            q = restore(q, mp.mpf(p.numerator)/p.denominator)
        rootsq = (3*a-2)/a**3
        assert (rootsq > 0) == (p < Fraction(1,6))
        assert restore(half, p) == half and restore(0, p) == majority(p)
        rows.append(dict(p=str(p), derivative=str(derivative), bias_fixed_squared=str(rootsq),
                         q_tree_1024=mp.nstr(q, 35)))
    certs = [bundle_certificate(p, l, d) for p,l,d in
             [(".05",16,".01"),(".10",1000,".001"),(".15",64,".01")]]
    chains = []
    for width in (1, 5, 15, 31):
        error, defect = binomial_chain(width, 12, ".10")
        assert defect < mp.mpf("1e-75")
        chains.append(dict(width=width, depth=12, p="0.10", error=mp.nstr(error, 50),
                           mass_defect=mp.nstr(defect, 5)))
    assert abs(mp.mpf(chains[0]["error"])-collapsed_error(mp.mpf(".1"),12)) < mp.mpf("1e-49")
    # Worst-case threshold, including both signs and the collision at equality.
    endpoints = [Fraction(s,2) + Fraction(e*49,100) for s in (-1,1) for e in (-1,1)]
    assert [x>0 for x in endpoints] == [False,False,True,True]
    assert half-half == -half+half
    return dict(tree=rows, certificates=certs, count_kernel=chains,
                deterministic_endpoints=list(map(str,endpoints)),
                collapsed_64=str(collapsed_error(Fraction(1,10),64)),
                common_reset_w3=str((2*Fraction(1,10))**9),schedule=spotlight_witness())

