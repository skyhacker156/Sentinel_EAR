# 001-E Phase 5: prior art

| Area | Source | What it already covers | Effect on the proposal |
|---|---|---|---|
| Choice under partial identification | [Manski 2005](https://doi.org/10.3386/w11675) | When data cannot settle which of two options is better, the minimax-regret rule splits between them | Same structure as result 3: randomize when data cannot decide |
| Statistical treatment rules | [Manski 2004](https://doi.org/10.1111/j.1468-0262.2004.00530.x) (not read in full) | Regret-based choice from sample data | The decision frame exists |
| Minimax regret | [Savage 1951](https://doi.org/10.1080/01621459.1951.10500768) (not read in full) | The regret criterion | Used unchanged |
| Robust observation selection | [Krause et al. 2008](https://www.jmlr.org/papers/v9/krause08b.html) | Selecting observations against the worst of several objectives, including robust experimental design; hard in general for subsets | Covers the bounded problem. Choosing one of 256 needs only enumeration; their paper does not treat mixed strategies |
| Transfer across families | [Ben-David et al. 2010](https://proceedings.mlr.press/v9/david10a.html) | Without an assumption linking source and target, no learner succeeds | Same shape as probe-to-target transfer |
| No free lunch | [Wolpert & Macready 1997](https://doi.org/10.1109/4235.585893) (not read in full) | Gains on one problem class are paid for on others | Warns that test families would decide a selector contest |
| System identification | [Mehra 1974](https://doi.org/10.1109/TAC.1974.1100701) (not read in full) | Designing inputs to estimate a system | What probing can do: learn the channel |
| Active sensing | [Naghshvar & Javidi 2013](https://doi.org/10.1214/13-AOS1144) (not read in full) | Choosing sensing actions to learn about a state the observations depend on | Does not apply when observations do not depend on the target |
| Detection of unknown signals | [Urkowitz 1967](https://doi.org/10.1109/PROC.1967.5573) (not read in full) | Energy detector for an unknown deterministic signal in Gaussian noise | Unknown shape is handled in the detector, not by choosing an environment |
| Robust detection | [Kassam & Poor 1985](https://doi.org/10.1109/PROC.1985.13167) (not read in full) | Minimax design over classes of uncertainty | Robustness needs a stated class |
| Sensor selection | [Joshi & Boyd 2009](https://doi.org/10.1109/TSP.2008.2007095) (not read in full) | Choosing sensors under a known measurement model | Analytic selection when the noise law is known |
| Correlated noise | [Zohary et al. 1994](https://doi.org/10.1038/370140a0) (not read in full; a correction is listed and was not opened) | Correlated noise limits the benefit of pooling | The rho term is not new |
| Injection testing in practice | [Abbott et al. 2019](https://doi.org/10.1103/PhysRevD.100.024017) (not read in full) | Detection efficiency measured by injecting simulated waveforms into detector data | Established method; efficiency is reported for the waveforms injected |

No source found supports universal environment selection from probes, and results 1 to 3 show why. This was a targeted search, not a systematic review; crowding and alpha-decay work in finance was outside the listed areas and not searched.

Coverage: papers without a "not read in full" mark were read through a fetch tool's summary of their full text, and for Krause et al. the summary covered the first 100,000 of 116,140 characters. Check any exact statement against the paper before reusing it.
