# TRX-001-B prior-art check, with a financial-market rotation

Bounded literature check, 16 Dec 2026. Documentary only: no data acquired, no experiment run. HFX-001 STOP. Activation NONE. Frozen design: TRX-001-B (bd68080) with TRX-001-B-C1.

## Bottom line

TRX-001-B's broad premise is established. Departure delays propagate through aircraft turnarounds and airport congestion, and recent delay states predict future delays. Its precise question is narrower and I found no paper that answers it directly: does an index of delays that had already cleared one to six hours earlier (H) improve prediction of a turning aircraft's departure delay beyond a rich description of the current state (remaining turnaround, outstanding backlog, scheduled demand, last-hour flow)?

Queueing theory gives a clear prior. If the current state is complete, the past should add almost nothing. So any benefit from H most likely stands in for state the model cannot see: traffic-management programmes, weather-driven capacity cuts, crew and aircraft positions. The design already bounds its claim that way.

The experiment is therefore defensible and cheap (public BTS data), but its likely outcomes are "no history benefit" or "benefit explained by unobserved capacity state". The most valuable change would be to obtain the 2024 traffic-management advisory record before the freeze, which the design already allows.

The financial analogues of both TRX-001-B and MINI-008 to 011 are among the most studied questions in market microstructure and asset pricing. A rotation back to markets is sensible only as a governance tool, not as a search for edge.

## The aviation question

### What is already established

Delay propagation along aircraft rotations is a mature topic. Work on airline schedules analysed how planned turnaround slack lets delays spread ([AhmadBeygi 2008](https://doi.org/10.1016/j.jairtraman.2008.04.010) (not read in full)). An analytical-econometric model splits each aircraft's daily delays into propagated and newly formed parts using flight and ground buffers ([Kafle 2016](https://doi.org/10.1016/j.trb.2016.08.012) (not read in full)). Network models combine per-airport queueing engines with a propagation algorithm across the 34 busiest US airports ([Pyrgiotis 2013](https://doi.org/10.1016/j.trc.2011.05.017) (not read in full)), and data-driven models reproduce system-wide propagation through rotations, connections and congestion ([Fleurquin 2013](https://doi.org/10.1038/srep01159) (not read in full)). TRX-001-B's remaining-turnaround term R is exactly the buffer this literature studies, so its first-stage models reproduce known structure.

That recent delay states help prediction is also documented. In a network model predicting departure delays two hours ahead on the 100 most-delayed US routes:
- the current delay states of the route's own top links and airports ranked just below time of day in variable importance (62.6 and 49.3 against 78.5);
- system-wide delay-state clusters added further information;
- classification error at a 60-minute threshold rose from 19.1% at two hours to 27.2% at 24 hours ([Rebollo 2012 conference paper](https://www.mit.edu/~hamsa/pubs/RebolloBalakrishnanICRAT2012.pdf); journal version [Rebollo 2014](https://doi.org/10.1016/j.trc.2014.04.007) (not read in full)).

That paper reports no direct ablation of the delay-state variables at two hours. Its states are also current (a two-hour median filter), not cleared history. So it shows that state matters, not that history matters beyond state.

### What theory predicts for H

Queueing theory predicts that history adds information only when the state description is incomplete. In a Markovian queue the current state is sufficient, and the influence of an initial condition fades: after an initial period, expected queue length approaches its steady value roughly as a decaying exponential, whatever the starting point ([Odoni 1983](https://doi.org/10.1287/opre.31.3.432) (not read in full)). Departure-runway queues have been modelled from the pushback schedule with transient queueing analysis and validated against observed taxi-out times ([Simaiakis 2016](https://doi.org/10.1287/trsc.2015.0603) (not read in full)).

Applied to TRX-001-B, this gives three expected outcomes:
1. **If B, A, D, C1 and R capture the congestion state:** H should add nothing, and the protocol would return no history benefit.
2. **If H helps:** the most likely carriers are state components missing from the model: ground delay programmes and ground stops, weather capacity cuts, carrier crew and aircraft disruptions, and destination restrictions. Those are memory-like only because they are unobserved.
3. **A genuine non-Markovian effect** (for example fatigue or a recovery that physically lags beyond what the queue explains) would be the novel outcome. It is the least likely, and it could not be separated from point 2 without the traffic-management record.

### Assessment of TRX-001-B

The broad premise is known, and the narrow incremental test appears unanswered in what I found. The outcome is predictable in direction by first principles, and the frozen claim bound already says a benefit "may be TMI status".

The strongest improvement available is the design's own pre-freeze amendment: obtain an official 2024 advisory export (ground delay programmes and ground stops, with issuance times) and add TMI_BOS and TMI_DEST from M2 onward. With it, a positive H result would mean something. Without it, the study can mainly confirm that cleared history carries little beyond state, which is consistent with theory but of limited value.

The δ = 0.5 min threshold is also small against typical departure-delay prediction errors. The 20.9-minute median error above is for a different task and horizon, but it shows the scale. That is fine for detecting an effect, but practical relevance would need a separate argument.

## Rotation to financial markets

### Structural mapping

The order book is itself a queueing system, so the TRX-001-B constructs translate directly:

| TRX-001-B | Market analogue |
|---|---|
| Outstanding departures B, age-weighted A | Depth deficit and order-imbalance state of the book |
| Last-hour completed flow C1 | Recent trade and order flow |
| Published schedule D | Scheduled events (auctions, data releases) |
| Cleared disturbance index H (decay 120 min) | Decayed index of past liquidity shocks |
| Departure delay Y | Spread or depth recovery after a shock |

### How much is already known

The market version of TRX-001-B's question is answered far more thoroughly than the aviation one. Two findings settle most of it:
- **Recovery is fast in liquid names.** On 30 ASX stocks over twelve weeks in 2009, the bid depth taken out by a market order recovered with a median half-life of about 0.9 s in large stocks. The spread recovered with a half-life of 1.7 s. Depth behind the best prices took about 19 s in mid caps and 35 s in small caps ([Lo 2015](https://doi.org/10.1016/j.jedc.2015.09.012)).
- **History is part of the standard model.** Self-exciting (Hawkes) models of order flow, in which past events raise current intensity, are a standard tool. Fitted models are often near the stability limit ([Bacry 2015](https://doi.org/10.1142/s2382626615500057) (not read in full)). Optimal-execution theory builds book resilience in as a recovery rate ([Obizhaeva 2013](https://doi.org/10.1016/j.finmar.2012.09.001) (not read in full)).

A market TRX-001-B would therefore reproduce known results.

The MINI-008 to 011 finding also has well-documented market counterparts:
- Time-series momentum persists for one to twelve months and partially reverses over longer horizons ([Moskowitz 2012](https://doi.org/10.1016/j.jfineco.2011.11.003) (not read in full)).
- Momentum strategies suffer partly forecastable crashes in panic states ([Daniel 2016](https://doi.org/10.1016/j.jfineco.2015.12.002) (not read in full)).
- Searching for new return predictors carries a severe multiple-testing burden, under which many published factors are likely false discoveries ([Harvey 2015](https://doi.org/10.1093/rfs/hhv059) (not read in full)).

### Options, ranked

1. **Governance tool (recommended if markets are the direction).** MINI-008 to 011 produced a deployable idea: compare a model's learned response with the realised response on recent labelled data (an s*-style slope check). Choose among keep, remove, reverse or refit by preregistered rules, with "recovery is not attribution" built in. Offline, on public historical data and a known signal such as time-series momentum, this could be tested for detection delay and false-alarm rate around documented regime breaks. It fits Sentinel's governance focus, needs no edge claim, and stays inside HFX-001 STOP as an offline study. The limits matter: markets have no planted truth, a retrospective slope uses realised outcomes, and the costly part is the false-alarm rate.
2. **Market resiliency analogue of TRX-001-B.** This is feasible offline (PRED-002's order-book work is the nearest existing track), but it is heavily studied and would mostly reproduce known resiliency and self-excitation results.
3. **Direct signal search.** Not recommended. HFX-001 STOP stands, and the multiple-testing literature above says a single-team search across candidate signals has a high false-discovery risk.

Any market step needs separate founder authorization, stays offline and historical, and leaves HFX-001 STOP and Activation NONE unchanged.

Coverage: The search used web search, Consensus and the Lacuna ML corpus, without a citation-graph walk, so older operations-research and econometrics work may be missed. Rebollo 2012 and Lo 2015 came to me as a fetch tool's account of their full text, not the papers' own text, so check an exact number against the paper before reusing it; Rebollo 2014's journal text, Odoni 1983 and Pyrgiotis 2013 could not be opened.
