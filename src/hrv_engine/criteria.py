"""Operational code lengths, receptor diagnostics and intervention readouts."""
import math
import numpy as np

WINDOW = 24
D_MIN = 1.12
COHERENCE_MAX = .97
CAUSAL_MIN = 1.e-5
AXIS_COST = .001


def fit(x,y):
    return np.linalg.lstsq(x,y,rcond=1.e-8)[0]


def design(x):
    return np.column_stack((np.ones(len(x)),x))


def residual_bits(residual, scale, resolution=.025):
    """Gaussian residual code with a fixed quantizer. Common constants cancel."""
    scale = np.maximum(resolution,np.asarray(scale))
    return float(np.sum(np.log2(np.sqrt(2*np.pi)*scale/resolution)
                        + .5*(residual/scale)**2/math.log(2)))


def predictive_code(x,y,cut):
    x = design(x)
    beta = fit(x[:cut],y[:cut])
    err = y-x@beta
    scale = np.sqrt(np.mean(err[:cut]**2,axis=0))
    return residual_bits(err[cut:],scale) + beta.size*math.log2(cut)/2


def pair_statistics(hist_a,hist_b):
    # Match timestamps even when birth times differ.
    a = {r[0]:r[1] for r in hist_a}
    both = [(a[r[0]],r[1]) for r in hist_b if r[0] in a][-WINDOW:]
    if len(both)<WINDOW:
        return None
    y = np.array(both)
    cov = np.cov(y.T)
    denom = np.sum(cov*cov)
    deff = float(np.trace(cov)**2/denom) if denom>0 else 0.
    coh = float(abs(cov[0,1])/np.sqrt(max(1.e-30,cov[0,0]*cov[1,1])))
    cut = (len(y)-1)//2
    separate = sum(predictive_code(y[:-1,i],y[1:,i],cut) for i in range(2))
    overhead = {"coordinator_coordinates":4.,"channels":4.,"memory":2.,"boundary":2.}
    integrated = predictive_code(y[:-1],y[1:],cut) + sum(overhead.values())
    return dict(series=y.tolist(),d_eff=deff,coherence=coh,separate_bits=separate,
                integrated_bits=integrated,overhead=overhead,delta_L=separate-integrated)


def receptor(records, axes, reserve, mode, rng):
    if len(records)<36:
        return None
    # Split on time so messages sent together cannot straddle fit and holdout.
    records = records[-96:]
    ticks = sorted({r[0] for r in records})
    if len(ticks)<12:
        return None
    pivot = ticks[len(ticks)*2//3]
    train = [r for r in records if r[0]<pivot]
    test = [r for r in records if r[0]>=pivot]
    x = np.array([r[2] for r in train])
    y = np.array([r[3] for r in train])
    xt = np.array([r[2] for r in test])
    yt = np.array([r[3] for r in test])
    u = np.asarray(axes).T
    resid = x-(x@u)@u.T
    lead = np.linalg.svd(resid,full_matrices=False)[2][0]
    axis = rng.normal(size=x.shape[1]) if mode=="random_axis_U" else lead
    axis = axis-u@(u.T@axis)
    norm = np.linalg.norm(axis)
    if norm<1.e-8:
        return None
    axis /= norm
    if axis[np.argmax(abs(axis))]<0:
        axis *= -1
    alignment = []
    for chunk in np.array_split(resid,3):
        v = np.linalg.svd(chunk,full_matrices=False)[2][0]
        alignment.append(float(abs(v@axis)) if np.linalg.norm(chunk)>1.e-8 else 0.)
    extended = np.column_stack((u,axis))
    full = fit(design(x@extended),y)
    base = fit(design(x@u),y)
    yfull = design(xt@extended)@full
    yclamp = yfull-(xt@axis)*full[-1]
    den = max(1.e-9,float(np.var(yt)))
    gains = ((yt-yclamp)**2 - (yt-yfull)**2)/den
    utility = float(np.mean(gains))
    transfer = {}
    for child in sorted({r[1] for r in test}):
        ix = np.array([r[1]==child for r in test])
        transfer[str(child)] = float(np.mean(gains[ix]))
    train0 = y-design(x@u)@base
    train1 = y-design(x@extended)@full
    bits0 = residual_bits(yt-design(xt@u)@base,np.sqrt(np.mean(train0**2)))
    penalty = (x.shape[1]+1)*math.log2(len(x))/2
    bits1 = residual_bits(yt-yfull,np.sqrt(np.mean(train1**2)))+penalty
    criteria = [min(alignment)>.65,utility>.005,reserve>=AXIS_COST,
                sum(v>0 for v in transfer.values())>=2,bits0>bits1]
    accept = all(criteria)
    if mode in ("cov_only_U","random_axis_U"):
        accept = criteria[2]
    if mode=="fixed_U":
        accept = False
    return dict(axis=axis.tolist(),persistence=alignment,utility=utility,reserve=reserve,
                cross_child=transfer,base_bits=bits0,extended_bits=bits1,dimension_bits=penalty,
                criteria=list(map(bool,criteria)),accepted=bool(accept),pivot=pivot,
                holdout_n=len(yt),before_dimension=u.shape[1])

