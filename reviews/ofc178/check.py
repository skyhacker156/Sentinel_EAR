"""Run against the candidate with harness, harness/tests_i and ofc164 on PYTHONPATH."""
import json
import sys
from unittest.mock import patch

import test_p21_paper as fixture


def observe(stage, field, value, omit=False):
    f = fixture.Paper()
    f.setUp()
    folder = f.stepf() if stage == "PRE_START" else None
    original = f.venue.handle

    def response(method, target, body):
        status, data = original(method, target, body)
        if target == "/v2/account":
            data = dict(data)
            if omit:
                del data[field]
            else:
                data[field] = value
        return status, data

    refused = False
    with patch.object(f.venue, "handle", response):
        try:
            if folder is None:
                folder = f.stepf()
                fixture.PP.verify_renewal(folder, journal=f.journal().records)
            else:
                f.execute("run", folder / fixture.PP.RENEWAL_FILE, folder)
        except SystemExit as exc:
            if "account not eligible" not in str(exc) or field not in str(exc):
                raise
            refused = True
    posts = len(f.posts())
    intents = len(f.journal().of_type("SEND_INTENT"))
    valid = field == "trading_blocked" and value is False and not omit
    print(json.dumps([stage, field, value, omit, refused, posts, intents]))
    if valid:
        return not refused and (stage != "PRE_START" or posts > 0)
    return refused and posts == intents == 0


if __name__ == "__main__":
    fixture.setUpModule()
    try:
        results = [observe(stage, field, value, omit)
                   for stage in ("STEP_F", "PRE_START")
                   for field, value, omit in (
                       ("trading_blocked", False, False), ("trading_blocked", True, False),
                       ("trading_blocked", "False", False), ("shorting_enabled", "False", False),
                       ("account_blocked", "False", False), ("currency", "EUR", False),
                       ("currency", None, True))]
    finally:
        fixture.tearDownModule()
    sys.exit(0 if all(results) else 1)
