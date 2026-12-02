"""Offline binding continuity and Option B checks on an exact candidate checkout."""

import os
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "EAR-0024")]
from ear0024_cx_targeted import r20_checks
from ear0025_order_falsifiers import forbidden_network, require


def binding_checks(tmp):
    from sl_pt_001i import binding
    from sl_pt_001i.lifecycle import GovernanceRefusal
    from test_ear0025_closure import CX02_PrivateBinding, bound_domain
    from test_i4_execution import FakeAlpaca
    from sl_pt_001i import mode_a

    fixture = CX02_PrivateBinding()
    fixture.home = str(tmp / "domain")
    _, report = bound_domain("acct-A", home=fixture.home)
    venue = FakeAlpaca(account_id="acct-A")
    root = str(tmp / "root-a")
    try:
        fixture.build(FakeAlpaca(account_id="acct-B"), root, report, lock=True)
    except GovernanceRefusal as exc:
        require("different account" in str(exc), "wrong substitution refusal")
    else:
        raise AssertionError("equal-balance substitution accepted")
    engine = fixture.build(venue, root, report, lock=True)
    try:
        require(engine.authority == "ACTIVE", "same-account control did not reach authority")
        code = """
import sys
sys.path.insert(0, sys.argv[1])
from sl_pt_001i.binding import BindingRefused, acquire_authority
try:
    acquire_authority(sys.argv[2])
except BindingRefused as exc:
    if "authority is held" not in str(exc):
        raise
else:
    raise AssertionError("second process acquired authority")
"""
        subprocess.run([sys.executable, "-B", "-I", "-c", code, sys.path[0], fixture.home],
                       check=True, timeout=10)
    finally:
        mode_a.release_lock(engine.lock_path)

    with patch.dict(os.environ, {"SL_PT_001I_STATE_REGISTRY": str(tmp / "alternate.json")}):
        try:
            fixture.build(venue, str(tmp / "root-b"), report, lock=True)
        except GovernanceRefusal as exc:
            require("another paper state root" in str(exc), "wrong competing root refusal")
        else:
            raise AssertionError("alternate root accepted")
    engine = fixture.build(venue, root, report, lock=True)
    try:
        require(engine.authority == "ACTIVE", "same-root restart failed")
        require(not any(row["method"] == "POST" for row in venue.requests), "unexpected synthetic order")
    finally:
        mode_a.release_lock(engine.lock_path)
    require(not Path(binding._paths(fixture.home)["lock"]).exists(), "lock remained after release")
    print("PASS equal-balance substitution, competing process, alternate root, and same-root restart")


def main():
    harness = Path(sys.argv[1]).resolve() / "harness"
    sys.path[:0] = [str(harness), str(harness / "tests_i")]
    for key in ("APCA_API_KEY_ID", "APCA_API_SECRET_KEY"):
        os.environ.pop(key, None)
    with tempfile.TemporaryDirectory() as tmp, patch.object(tempfile, "tempdir", tmp), \
            patch.object(socket.socket, "connect", forbidden_network), \
            patch.object(socket.socket, "connect_ex", forbidden_network), \
            patch.object(socket, "create_connection", forbidden_network):
        binding_checks(Path(tmp))
        r20_checks(Path(tmp), "B")


if __name__ == "__main__":
    main()
