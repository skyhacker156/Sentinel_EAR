# TRX-001-V0 | PASS

[Freeze and targeted C2 PASS](FREEZE.md) at ac8ff17618d4af500ed1e571c7fc04281eac4682. [Benchmark](v0.py) pinned before execution at f7e6acfbee196b31abfb15d9fa51ff762c28c667. [Reproduction and generator assumptions](METHODS.md) · [lock](environment.lock) · [supervisor result](summary.json).

One synthetic BOS world, independent PHX stream, 362 dates × 220 pairs. Two sequential fresh processes rebuilt X, fit only M4x on the training complement of fold 0 and predicted fold 0. No limit triggered. Peak reported below is the larger of worker high-water and supervisor sampled RSS in decimal MB. The host had 10.45 GB total RAM and no swap. The actual address-space guard was 8,344,252,672 bytes, below the 12 GB authorization. Each fit had a 2,700-second deadline.

| Run | Build s | Fit s | Worker s | Peak MB | HiGHS | Iterations |
|---|---:|---:|---:|---:|---|---:|
| [1](one.json) | 9.318 | 470.143 | 479.471 | 718.029 | 7 optimal | 81,691 |
| [2](two.json) | 10.066 | 466.926 | 477.000 | 717.963 | 7 optimal | 81,691 |

Both SciPy statuses were 0. Training CSR was 59,840 × 285 with 2,200,139 nonzeros. Test CSR was 19,800 × 285 with 728,161 nonzeros. Sparse equality system was 59,840 × 119,965 with 2,319,819 nonzeros.

X, Y, ordered pair identifiers and column lists matched. The supervisor and a separate cmp comparison found byte-identical predictions. [One shared binary](predictions.f64le) contains 19,800 little-endian float64 values in held-out pair order, 158,400 bytes. Raw SHA-256 f3932189e3da8b0b35679b18ed03aa16d1e6b40c27a62e0edf840a6b7c2c265d. Protocol-framed prediction SHA-256 adf5752815ae2c2fd5b5cf5d77e95ef03721b8eb2f13bf504eac5e7007169552.

## V1 planning only

Mean fit 468.535 s × 1,816 fits gives 236.35 serial hours. Mean build 9.692 s × 126 host builds (40 worlds plus two full repeats, three hosts each, reusing SV5 panels for SV7) adds 0.34 h, giving **236.69 hours or 9.86 days** with full build reuse. Charging a full V0 build per fit instead gives **241.24 hours**. These scenarios use one BOS fold as the proxy for every model and host. Neither is a runtime bound. SV6 calibration, bootstrap work, audits, I/O and other verification overhead are unmeasured. Peak V0 memory was 0.718 GB for a worker. Allow additional memory for campaign panels, orchestration and any simultaneous workers. No V1 memory guarantee follows.

V0 establishes computational feasibility and repeatability for this world only. No V1, acquisition, historical execution or financial activity. HFX-001 STOP preserved. Activation NONE.
