# OFC-112 · Release semantics checkpoint

Baseline 0d6923d95a96b371e8dc38edd106cf784f15bf18. Directive 8e4bc283b567fac81632f4117b99c1604dc8f470. Founder adoption 5e6de485ecafa3521b521cb152c80397e7ef2fef remains offline only.

The v2 design at c1cab91e678f6426691bb63e89eedb41c00279ae requires a D11R pass on the root for operational_release(). E10 requires zero adapter calls in the absence of that release. S-6 and adopted FD-F3-3 require the adapter observation during D11R to produce the pass. Applied to all stages literally, E10 makes that first observation unreachable. Ignoring E10 at preflight without explicit scope would introduce a release exception. This affects which behavior the offline harness must prove.

Proposed clarification for the offline model: D11R is a separately gated read-only capability, using a prior accepted report and private receipt for the read-only binding check. E10 applies to execution-stage adapter calls. During D11R a missing D11R authorization must yield zero adapter calls; a valid synthetic D11R authorization permits only the fixture metadata GET and has no execution authority. Execution remains disabled. If D11R instead needs another bootstrap rule, identify its authorized input. Existing preflight.py writes a receipt after producing its report; E9 requires the renewal check itself to leave the registry unchanged.

Per OFC-112 stop on ambiguous release semantics, the branch contains this checkpoint only. No candidate or new test results. Next owner: founder/strategic coordination for the scope clarification only. Activation NONE. Track A HOLD.
