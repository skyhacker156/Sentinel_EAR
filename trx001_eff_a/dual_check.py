# Claude TRX-001-EFF-A tiny mathematical check (NOT the benchmark; synthetic toy only).
import time, numpy as np, scipy, scipy.sparse as sp
from scipy.optimize import linprog
assert np.__version__=="2.3.5" and scipy.__version__=="1.17.0"
rng=np.random.Generator(np.random.PCG64(1))
def toy(n,p_ind,discrete=True):
    B=rng.integers(0,20,n).astype(float); R=rng.integers(2,46,n).astype(float)
    cat=rng.integers(0,p_ind+1,n)
    cols=[np.ones(n),B,R,np.sqrt(B+1)]+[(cat==k).astype(float) for k in range(1,p_ind+1)]
    X=np.column_stack(cols)
    noise=rng.integers(-7,8,n) if discrete else rng.standard_normal(n)*4
    y=(7+3*B+(46-R)//4+noise).astype(float)
    return sp.csr_matrix(X),y
def primal(X,y,method):
    n,p=X.shape; I=sp.eye(n,format='csr')
    t=time.monotonic(); r=linprog(np.r_[np.zeros(p),np.ones(2*n)],A_eq=sp.hstack([X,I,-I],format='csr'),b_eq=y,
        bounds=[(None,None)]*p+[(0,None)]*(2*n),method=method); dt=time.monotonic()-t
    return r.x[:p],r.fun,r.status,dt,r.nit
def dual(X,y,method):
    n,p=X.shape
    t=time.monotonic(); r=linprog(-y,A_eq=X.T.tocsr(),b_eq=np.zeros(p),bounds=(-1,1),method=method); dt=time.monotonic()-t
    beta=-r.eqlin.marginals   # sign convention determined below by objective check
    return beta,-r.fun,r.status,dt,r.nit,r.x
for disc in (True,False):
    X,y=toy(6000,30,disc); Xt,yt=toy(2000,30,disc)
    b0,f0,s0,t0,i0=primal(X,y,'highs')
    obj=lambda b: np.abs(y-X@b).sum()
    print(f"discrete_y={disc} n={X.shape[0]} p={X.shape[1]}")
    print(f"  primal/highs: status={s0} lp_obj={f0:.6f} recomputed={obj(b0):.6f} t={t0:.2f}s iters={i0}")
    for m in ('highs-ds','highs-ipm'):
        b,f,s,t,it,d=dual(X,y,m)
        r=y-X@b; zero=np.sum(np.abs(r)<=1e-7)
        inner=np.sum((np.abs(r)<=1e-7)&(np.abs(d)<1-1e-9))
        print(f"  dual/{m}: status={s} lp_obj={f:.6f} recomputed={obj(b):.6f} t={t:.2f}s iters={it} "
              f"max|pred diff vs primal|={np.max(np.abs(Xt@b-Xt@b0)):.3e} testMAE diff={np.abs(yt-Xt@b).mean()-np.abs(yt-Xt@b0).mean():+.3e} "
              f"zero_resid={zero} (p={X.shape[1]}) zero_resid_with_|d|<1={inner}")
# --- non-uniqueness probe on the continuous-noise toy (last X,y) ---
b_ds=dual(X,y,'highs-ds')[0]
o0,o1,om=obj(b0),obj(b_ds),obj(0.5*(b0+b_ds))
print(f"probe: obj(primal)={o0!r} obj(dual-ds)={o1!r} obj(midpoint)={om!r} rel_gap_mid={(om-min(o0,o1))/o0:.3e}")
print(f"probe: zero residuals primal={np.sum(np.abs(y-X@b0)<=1e-7)} dual-ds={np.sum(np.abs(y-X@b_ds)<=1e-7)}; max|beta diff|={np.max(np.abs(b0-b_ds)):.3e}")
