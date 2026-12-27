"""SYMBIONT-ACCUMULATION-001-V0: minimal cumulative-interpretation engine (read-only).
Builds claim cards, checks provenance, applies the four-category gate, writes ledger.jsonl and PERSPECTIVES.md.
Interpreter = Claude, in-session (no API spend). Quote matching is provenance only; it never implies novelty."""
import json, re, hashlib, sys
sys.path.insert(0, ".")
from record_adapter import verify as git_verify
SEAL = re.compile(r"(ENG-001-A data|holdout value|sealed value)", re.I)   # cards may name the seal, never carry its values
R = lambda q,b,p,quote,status="author-only",stop=False: dict(q=q,src="record",ref=b,path=p,quote=quote,status=status,stop=stop)
W = lambda q,url,quote: dict(q=q,src="wikipedia",ref=url,quote=quote,status="encyclopedic")
L = lambda q,loc,cite,quote: dict(q=q,src="literature",ref=loc,cite=cite,quote=quote,status="published")
CARDS = {
 # Q1 biological adaptation
 "W1": W(1,"https://en.wikipedia.org/wiki/Bet_hedging_(biology)","individuals lower their expected fitness in exchange for a lower variance in fitness"),
 "R1a":R(1,"origin/claude/bio-market-transfer-001-a","bio-market-transfer-001-a/1_ASSESSMENT.md","No biological early-warning signal is worth carrying into markets as a predictor."),
 "R1b":R(1,"origin/claude/bio-market-transfer-001-a","bio-market-transfer-001-a/1_ASSESSMENT.md","the test may add nothing beyond ordinary model selection."),
 "R1c":R(1,"origin/codex/cgd-002","CGD-001-V.md","Four different quantities (they must not be conflated)",status="verified (reproduced)"),
 "L1": L(1,"PMC4384894","Donaldson-Matasci, Bergstrom, Lachmann 2010, Oikos, 'The fitness value of information'","in special circumstances, information value and information-theoretic measures may be related"),
 # Q2 inference without full-state reconstruction
 "W2": W(2,"https://en.wikipedia.org/wiki/Observability","is called a state observer for that system, such as Kalman filters"),
 "R2a":R(2,"origin/claude/inferential-advantage-001-b","inferential-advantage-001-b/INFERENTIAL-ADVANTAGE-001-B.md","the two architectures are identical, even when the model is wrong",status="STOP",stop=True),
 "R2b":R(2,"origin/claude/inferential-advantage-001-b","inferential-advantage-001-b/INFERENTIAL-ADVANTAGE-001-B.md","It belongs to model reduction and reduced-order filtering, which are established fields.",status="STOP",stop=True),
 "R2c":R(2,"origin/claude/obs-001-c","OBS-001-C_CLAUDE_REVIEW.md","the information available at t cannot determine whether to retain, remove or reverse the correction"),
 "L2": L(2,"doi:10.1073/pnas.2113750119","Montanari, Duan, Aguirre, Motter 2022, PNAS, 'Functional observability and target state estimation in large-scale networks'","achieves the same estimation quality with substantially less sensing and computational resources"),
 # Q3 collective behaviour under shared AI assistance
 "W3": W(3,"https://en.wikipedia.org/wiki/The_Wisdom_of_Crowds","The three conditions for a group to be intelligent are diversity, independence, and decentralization."),
 "R3a":R(3,"origin/claude/market-collective-001-adj","market-collective-001-a/MARKET-COLLECTIVE-001-A_ASSESSMENT.md","Forecast errors are correlated across vendors."),
 "R3b":R(3,"origin/claude/market-collective-001-adj","market-collective-001-adj/MARKET-COLLECTIVE-001-ADJ.md","Anticipating collective AI-assisted trading behavior",status="founder: open question, no work authorized; market-level causal work STOP",stop=True),
 "R3c":R(3,"origin/codex/cgd-002","CGD-001-V.md","independent verification of the capital-growth boundary experiment",status="verified (reproduced)"),
 "L3": L(3,"arXiv:2101.05853 (PNAS 118(22) e2018340118)","Kleinberg and Raghavan 2021, PNAS, 'Algorithmic monoculture and social welfare'","even when the algorithm is more accurate for any one agent in isolation"),
 "L3b":L(3,"arXiv:2506.07962","'Correlated Errors in Large Language Models' (2025, arXiv preprint)","how correlated are different models, and what explains correlation?"),
}
# links: step W=after Wikipedia, R=after +record, L=after +literature. cat ∈ factual|existing|analogy|opportunity
LINKS = [
 # ---- Q1
 dict(id="Q1-1",q=1,step="W",ends=["W1"],cat="factual",effect="Biology's adaptation-to-uncertainty method is variance-for-robustness trading, judged by geometric not arithmetic mean."),
 dict(id="Q1-2",q=1,step="R",ends=["W1","R1a"],cat="factual",effect="Sentinel already tested biology as a *signal* source and rejected it. Bet hedging is not a signal: it is an allocation rule. A keyword search of the record (bet hedging, Kelly, symbiosis, biology) finds no assessment of allocation-rule transfer from biology. That is a search result, not a novelty finding."),
 dict(id="Q1-3",q=1,step="R",ends=["W1","R1c"],cat="factual",effect="CGD-001-V already separates expected return, geometric growth and Kelly fraction. That is the same arithmetic-versus-geometric distinction bet hedging rests on. The record holds the method without the biological name."),
 dict(id="Q1-4",q=1,step="L",ends=["L1","W1","R1c"],cat="existing",effect="The literature ties bet hedging to Kelly (1956) explicitly. So 'transfer the bet-hedging method' becomes 'already transferred, and already in Sentinel as CGD'. Novelty status: existing knowledge."),
 dict(id="Q1-5",q=1,step="L",ends=["R1b","R2b"],cat="factual",asserted=True,effect="Cross-question: BIO-MARKET's few-shot penalty p/(k−p−1) and INFERENTIAL-ADVANTAGE's crossover (p−q)/(N−p−1) are the same textbook parameter-cost term. Q2's context confirms C1's 'main doubt'. In the linear case the held-out-channel test is model selection."),
 dict(id="Q1-6",q=1,step="L",ends=["R1b","R2b"],cat="opportunity",test="On a nonlinear hidden-state model with known truth (the C1 design), does few-shot held-out-channel ranking of state dimension differ from AIC/FIC ranking?",kill="If the rankings agree on all pre-registered settings, C1 adds nothing and is closed.",stop_note="C1 is HOLD behind COUNTERPOSITION; this would be a synthetic, non-market test and reopens nothing.",effect="The only part of C1 that could survive is the nonlinear case."),
 dict(id="Q1-7",q=1,step="L",ends=["W1","R2c"],cat="analogy",effect="Bet hedging's 'keep both phenotypes' resembles OBS-001-C's minimax 'remove' action under non-identifiability. Structure only; no shared evidence."),
 # ---- Q2
 dict(id="Q2-1",q=2,step="W",ends=["W2"],cat="factual",effect="The encyclopedic frame is full-state observers (Kalman), with detectability as the weaker condition. Partial-state estimation is not the default framing."),
 dict(id="Q2-2",q=2,step="R",ends=["W2","R2a"],cat="factual",effect="Sentinel's STOP: with the same model and information, direct functional and full-state plug-in estimates are identical, so no inferential advantage exists. STOP preserved."),
 dict(id="Q2-3",q=2,step="R",ends=["R2a","R2c"],cat="factual",effect="OBS-001-C supplies the other half of 'reliable inference without full state'. When the target is not identified from the information, no architecture helps. Reliability is limited by identifiability, not by estimator design."),
 dict(id="Q2-4",q=2,step="L",ends=["L2","R2b"],cat="existing",effect="Functional observers win on sensing and compute, not on estimation quality. That matches IA §6's 'established fields' and the STOP. The third source does not contradict it. It moves the open practical question to *which measurements* suffice for a target, which is also established (graph-based sensor selection)."),
 dict(id="Q2-5",q=2,step="L",ends=["L2","R2c"],cat="opportunity",test="Express OBS-001-C's retain/reverse decision as a target functional. Does a stated release mechanism make that target functionally observable (rank condition) exactly when the record says the decision becomes identifiable?",kill="If a counterexample exists where the rank condition holds and the minimal pair still survives (or the reverse), the mapping fails.",stop_note="Mathematical only; OBS line and IA STOP untouched.",effect="This would turn OBS's identifiability verdict into a checkable measurement-design criterion."),
 dict(id="Q2-6",q=2,step="L",ends=["R2c","W2"],cat="analogy",effect="OBS's minimal pair resembles an unobservable subspace. Suggestive only until Q2-5's mapping is done."),
 # ---- Q3
 dict(id="Q3-1",q=3,step="W",ends=["W3"],cat="factual",effect="Collective accuracy needs diversity, independence and decentralization. Shared AI assistance attacks independence directly."),
 dict(id="Q3-2",q=3,step="R",ends=["W3","R3a"],cat="factual",effect="The record already holds the empirical premise: forecast errors correlate across GPT-4o, Claude and Gemini (mean 0.77 cited). Shared assistance can violate the independence condition at the level of model output."),
 dict(id="Q3-3",q=3,step="R",ends=["R3b"],cat="factual",effect="Founder ruling: market-level causal work is STOP on resources, and anticipation is an open question with no work authorized. Any perspective here stays at levels 1-2. STOP preserved."),
 dict(id="Q3-4",q=3,step="L",ends=["L3","W3"],cat="existing",effect="Monoculture can lower collective welfare even when the shared model is individually better. 'Shared AI lowers collective quality' is established theory, not a Sentinel proposition."),
 dict(id="Q3-5",q=3,step="L",ends=["L3b","R3a","R3c"],cat="factual",effect="**Contradiction inside Sentinel.** A-Team practice treats cross-model review (Claude verifying GPT, Codex verifying Claude) as independent verification. The record's own evidence, and a third source, say model errors correlate. The verification is less independent than its labels imply. Limit: exact recomputation (CGD-001-V) is not much affected; judgment-type reviews are."),
 dict(id="Q3-6",q=3,step="L",ends=["L3b","R3c"],cat="opportunity",test="From Sentinel's logged reviews, count defects found by one reviewer model and missed by another (e.g. Codex's three Version C defects, per RESEARCH-LEVERAGE-001-A §4). Estimate the pairwise catch overlap.",kill="If catch overlap is near total (each model's misses also missed by the others), cross-model review adds little beyond one reviewer; the A-Team review design must change.",stop_note="Uses Sentinel's own governance logs only; no market data; MARKET-COLLECTIVE STOP untouched.",effect="This is the one place where Q3 applies to Sentinel itself rather than to markets."),
]
def gate(link):
    ends=[CARDS[e] for e in link["ends"]]; cat=link["cat"]; notes=[]
    if any(SEAL.search(c["quote"]) for c in ends): return "REJECTED",["seal filter"]
    if cat=="existing" and not any(c["src"]!="record" for c in ends): cat="analogy"; notes.append("downgraded: no external source")
    if cat=="factual" and any(not c.get("prov_ok") for c in ends): cat="analogy"; notes.append("downgraded: provenance missing")
    if cat=="factual" and link.get("asserted"): cat="analogy"; notes.append("downgraded: author-asserted identity the spans do not state; checkable (both are the standard OLS excess-risk ratio, cf. Breiman–Freedman 1983 cited in IA-001-B); promote only after independent check")
    if cat=="opportunity":
        if not (link.get("test") and link.get("kill")): cat="analogy"; notes.append("downgraded: not falsifiable")
        elif any(c.get("stop") for c in ends) and not link.get("stop_note"): return "REJECTED",["touches STOP without note"]
        else: notes.append("novelty NOT assessed; for founder evaluation only")
    if any(c.get("stop") for c in ends): notes.append("STOP preserved, not reopened")
    return cat,notes

NAMES={"factual":"Factual connection","existing":"Existing knowledge","analogy":"Speculative analogy","opportunity":"Falsifiable research opportunity (novelty not assessed)"}
QS={1:"Transferable methods from biological adaptation research",2:"Reliable inference without full-state reconstruction",3:"Collective behavior under shared AI-assisted decision-making"}
STEPS={"W":"Source 1: Wikipedia","R":"+ Source 2: Sentinel record","L":"+ Source 3: literature (third source)"}
SUMMARY={
1:"What transfers from biological adaptation is a **decision rule under uncertainty** (trade mean for variance, judge by geometric growth), not a predictive signal. That rule is **existing knowledge** (Kelly 1956, made explicit in the bet-hedging literature) and is **already in Sentinel** as CGD-001-V. The record's rejection of biological *signals* stands. One narrow, falsifiable question survives: whether the held-out-channel test (C1) says anything beyond model selection outside the linear case (Q1-6).",
2:"With equal model and information, reliable inference of a target is limited by **identifiability, not estimator architecture**. The IA STOP stands. The third source agrees: functional observers save sensing and compute, not accuracy. It moves the practical question to **which measurements make a target estimable**, which is established theory. The cumulative step that the sources alone would not give is a proposed bridge (Q2-5) between OBS-001-C's non-identifiability verdict and the functional-observability rank condition. It is a checkable mapping, novelty not assessed.",
3:"Shared AI assistance undermines the **independence** condition for collective accuracy. Correlated model errors are in the record, and welfare loss from monoculture is established theory. The market-level question stays STOP/open by founder ruling. The perspective that appeared only after accumulation turns inward: **Sentinel's own cross-model verification is less independent than labelled** (Q3-5). That can be tested on Sentinel's review logs (Q3-6), with no market data."}
def render():
    out=["# SYMBIONT-ACCUMULATION-001-V0 | Cumulative perspectives for founder evaluation","",
    "Generated by `v0.py` from `ledger.jsonl`. Interpreter: Claude, in-session (no API spend). Every link names its cards; every card names its locator.",
    "**Quote matching is provenance only.** No link claims novelty. Opportunities are marked *novelty not assessed*, and an empty search is never evidence of novelty. STOPs preserved; no sealed data. **Activation NONE.**",""]
    for q in (1,2,3):
        out+=[f"## Q{q}. {QS[q]}",""]
        for st in "WRL":
            out+=[f"### {STEPS[st]}","","| Link | Admitted as | What changed in the perspective | Cards | Gate |","|---|---|---|---|---|"]
            for l in LINKS:
                if l["q"]==q and l["step"]==st:
                    extra=(" **Test:** "+l["test"]+" **Falsified if:** "+l["kill"]) if l["admitted"]=="opportunity" else ""
                    out.append(f"| {l['id']} | {NAMES.get(l['admitted'],l['admitted'])} | {l['effect']}{extra} | {', '.join(l['ends'])} | {'; '.join(l['gate_notes']) or '—'} |")
            out.append("")
        out+=["**Cumulative perspective after three sources.** "+SUMMARY[q],"","**Founder rating** (one per link above): useful-new / useful-known / wrong category / wrong.",""]
    out+=["## Cards","","| Card | Source | Locator | Quote (provenance only) | Status | Provenance |","|---|---|---|---|---|---|"]
    for k,c in CARDS.items():
        loc=c["ref"]+(":"+c["path"]+f" L{c.get('line')}" if c["src"]=="record" else "")+(" · "+c["cite"] if c.get("cite") else "")
        out.append(f"| {k} | {c['src']} | {loc} | \"{c['quote']}\" | {c['status']} | {c['prov']} |")
    open("PERSPECTIVES.md","w").write("\n".join(out)+"\n")

if __name__=="__main__":
    for k,c in CARDS.items():
        if c["src"]=="record":
            ln=git_verify(c["ref"],c["path"],c["quote"]); c["prov_ok"]=ln is not None; c["line"]=ln; c["prov"]="git byte-match" if ln else "FAILED"
        else:
            c["prov_ok"]=True; c["prov"]="transcribed from fetch/search tool output 2026-12-26; not byte-verified (host blocked from shell)"
        c["words"]=len(c["quote"].split())
    bad=[k for k,c in CARDS.items() if not c["prov_ok"]]
    led=[]
    for k,c in CARDS.items(): led.append({"type":"card","id":k,**c})
    for l in LINKS:
        cat,notes=l["cat"],[]; final,notes=gate(l)
        l["admitted"]=final; l["gate_notes"]=notes; led.append({"type":"link",**l})
    with open("ledger.jsonl","w") as f:
        for e in led: f.write(json.dumps(e,ensure_ascii=False)+"\n")
    print("cards",len(CARDS),"prov failures",bad,"max external quote words",max(c["words"] for c in CARDS.values() if c["src"]!="record"))
    from collections import Counter
    print(Counter((l["q"],l["admitted"]) for l in LINKS))
    render(); print("rendered")
