"""Run from accepted harness with package checker, tests_i and ofc164 on PYTHONPATH."""
import contextlib
import hashlib
import io
import json
from pathlib import Path
from unittest.mock import patch

import d15r_check as c
import test_p21_paper as t
from sl_pt_001i.journal import GENESIS

def local(mode, arg, value, expected, count=None):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        result = c.main([mode, "--home", f.home, arg, str(value)])
    assert result == expected, out.getvalue()
    if count:
        assert f"checks={count} " in out.getvalue(), out.getvalue()
    print(out.getvalue().splitlines()[-1])

t.setUpModule()
try:
    f = t.Paper()
    f.setUp()
    template = Path(c.__file__).with_name("FD-D15R_RELEASE_TEMPLATE.json")
    try:
        t.PP.check_release("smoke", template, c.sha(template), lambda: c.CANDIDATE, f.clock())
    except SystemExit as exc:
        assert "release times" in str(exc)
    else:
        raise AssertionError("template accepted")
    rp = f.tmp / "synthetic.json"
    rp.write_text(json.dumps(dict(verdict="PREFLIGHT_PASS", proposed_policy=dict(
        fields=f.policy.fields(), digest=f.policy.digest()))))
    digest = c.sha(rp)
    t.BD.record_d11_receipt(f.home, rp, t.ACCOUNT)
    f.d11r = rp
    h = "1".zfill(64)
    # execute receives synthetic release metadata directly. No operational record is issued.
    with patch.object(c, "D11R", digest), patch.object(c, "POLICY", f.policy.digest()), patch.object(t,"COMMIT",c.CANDIDATE):
        f.release_over = {"d11r_report_sha256": digest}
        f.answer = lambda _: "APPROVE"
        assert f.execute("smoke")[0] == 0 and "SMOKE_DECLINED" in f.out and not f.posts()
        home = Path(f.home)
        marker = home / "releases" / (h+".consumed")
        marker.parent.mkdir()
        marker.write_text("fixture witness only")
        local("pre","--d11r-report",rp,0,15)
        local("post","--release-sha256",h,0,21)
        local("post","--release-sha256","0"*64,1)
        lock = home / "authority.lock"
        lock.touch()
        local("pre","--d11r-report",rp,1)
        lock.unlink()
        reg = Path(t.BD._paths(f.home)["registry"])
        original = reg.read_bytes()
        doc = json.loads(original)
        doc["d11_receipts"][digest] = "0"*64
        reg.write_text(json.dumps(doc))
        local("pre","--d11r-report",rp,0,15)
        try:
            f.execute("smoke")
        except SystemExit as exc:
            assert "binding" in str(exc)
        else:
            raise AssertionError("wrong commitment accepted")
        reg.write_bytes(original)
        rows,path = c.read_journal(f.root)
        prev = GENESIS
        for r in rows:
            if r["type"]=="PROPOSAL":
                r["body"]["side"]="EXIT"
            if r["type"]=="DECLINED":
                r["body"]["proposal_id"]="different"
                r["seq"]+=10
            r["prev"]=prev
            prev=r["hash"]=hashlib.sha256(t.PP.jcs_bytes({k:r[k] for k in ("seq","prev","type","body")})).hexdigest()
        path.write_text("".join(json.dumps(r)+"\n" for r in rows))
        local("post","--release-sha256",h,0,21)
finally:
    t.tearDownModule()
