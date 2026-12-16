"""Run from repository root. Only reads preserved MINI-011 outputs."""
import hashlib, json
from pathlib import Path
import numpy as np
from scipy.stats import spearmanr

root = Path('trx001_mini011_e/run')
ref = json.loads((root/'aggregate.json').read_text())
rows = []
for k in '123':
    z = dict(np.load(root/f'evidence_k{k}.npz'))
    saved = ref['seed_results'][k]
    days, d = np.unique(z['S1_day'], return_inverse=True)
    n = len(days)
    # Recover exactly the archived bootstrap namespace and index stream.
    digest = hashlib.sha256(f'TRX-001-MINI-011|boot|{k}'.encode()).digest()
    rng = np.random.default_rng(int.from_bytes(digest[:16], 'little'))
    ix = np.empty((n, 2000), int)
    ix[0] = rng.integers(n, size=2000)
    for j in range(1,n):
        reset = rng.random(2000) < 1/7
        ix[j] = np.where(reset, rng.integers(n,size=2000), (ix[j-1]+1)%n)
    counts = np.array([np.bincount(x,minlength=n) for x in ix.T])
    denom = counts @ np.bincount(d)

    def interval(x):
        return np.percentile(x,[2.5,97.5])

    def check(section, name, point, bounds):
        old = saved[section][name]
        expected = [old.get('delta',old.get('est')),old['ci_low'],old['ci_high']]
        np.testing.assert_allclose([point,*bounds],expected,atol=1e-12,rtol=0)
        return bounds

    def effect(name, x, section='forward'):
        return check(section,name,x.mean(),interval((counts @ np.bincount(d,x))/denom))

    for s,side,sign in [('S2_', 'source_fwd',-1),('S4_', 'source_rev',1)]:
        assert np.array_equal(z[s+'day'],z['S1_day'])
        m = z[s+'avail']
        rho = spearmanr(z[s+'RH'][m],z[s+'u'][m])[0]
        assert sign*rho > 0 and effect('B',z[s+'errHF']-z[s+'errA'],side)[0]>0

    g = z['S1_gh']
    m = z['S1_avail'] & (g!=0)
    q = ((z['S1_y']-z['S1_p0'])[m])/g[m]
    order = q.argsort()
    w = abs(g[m])[order]
    pos = d[m][order]
    def median(weights):
        cum = weights.cumsum()
        return q[order[np.argmax(cum >= cum[-1]/2)]]
    star = median(w)
    assert max(w[q[order]<star].sum(),w[q[order]>star].sum()) <= w.sum()/2
    ci = check('forward','sstar',star,interval([median(w*c[pos]) for c in counts]))
    a,b,c,e,h,t,u,l,r = [z['S1_err'+i] for i in 'A B C D HF RM Q HM Z'.split()]
    gain, rem = a-e,e-t
    x = dict(Harm=a-h,Total=a-t,Gain_B=a-b,Gain_C=a-c,Gain_D=gain,Gain_Q=a-u,
             Gain_Z=a-r,Rem=rem,baseline_shift=h-l,joint_fit_coupling=b-h,
             P4a=gain-rem,P4b=3*gain-rem,P4c=rem-3*gain,P5=(a-h)/2-(a-u),
             P5p=(a-u)-(a-h)/2,PM=c-b)
    iv = {name:effect(name,v) for name,v in x.items()}
    # Sufficient conditions for the unique dominant class on this evidence.
    rows.append((iv,ci))
    cells = [f"{x[p].mean():.5f} [{iv[p][0]:.5f}, {iv[p][1]:.5f}]"
             for p in ("Harm","Total","Gain_B","Gain_C","Gain_D","Gain_Q")]
    cells += [f"{star:.5f} [{ci[0]:.5f}, {ci[1]:.5f}]"]
    cells += [f"{gain.mean()/x[p].mean():.3%}" for p in ("Total","Harm")]
    print("|", k, "|", " | ".join(cells), "|")
assert all(ref['evaluation']['controls'].values())
assert all(ci[1]<0 and all(iv[p][0]>0 for p in
           'Harm Total Gain_C Gain_B P4a P4b P5'.split()) for iv,ci in rows)
# P4a excludes unresolved/contributory, negative scale excludes shrinkage.
for p in ('P4c','P5p','PM'):
    assert any(iv[p][1]<0 for iv,ci in rows)
label = 'SIGN-MISMATCH DOMINANT'
assert label == json.loads((root/'terminal.json').read_text())['label']
print(label)
