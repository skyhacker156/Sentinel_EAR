"""FD-A-1 (OFC-131/OFC-132) offline F-3 operational constructor.

Unreachable from every CLI (mode_a and preflight refuse --p21 and do not import this module). Under FD-A-1 only the
synthetic StubBroker is admitted, here and independently in OfflineEnvelopeEngine; no real broker client is
constructed or importable from this module. Credentials are an in-memory mapping supplied by the caller; this module
reads none from the environment, files or a keystore.

Order reused from mode_a.build_engine (EAR-0025): (1) account read through the broker interface; (2) exclusive
authority lock, held for the whole invocation including every failure path; (3) bind_execution; (4) state-directory
lock; (5) engine construction; (6) resume. The bind_execution verifier is re-evaluated against a FRESH account read
before every observation and every send.
"""
import contextlib
import os
import threading
import time
from fractions import Fraction
from pathlib import Path

from . import binding as BD
from . import f3_transport
from .broker import StubBroker
from .f3_fixture import F3FixtureEngine
from .journal import Journal
from .ledger import Ledger
from .lifecycle import GovernanceRefusal
from .mode_a import _AUTHORITY_LOCKS, acquire_lock, release_lock, state_dir_for

STATE_SOURCE = "offline"                      # FD-A-1: synthetic only; never shares a folder with paper state
LOOPBACK = ("127.0.0.1", "::1")               # FD-A-1 offline boundary (OFC-133 A-G1)
_BOUNDARY = threading.Lock()                  # OFC-134: process-wide; serializes resolver substitution and capture


def _validated(endpoint):
    """Immutable snapshot of a loopback fixture endpoint, or ValueError."""
    try:
        host, port = endpoint
    except (TypeError, ValueError):
        raise ValueError("FD-A-1 offline boundary: endpoint must be (loopback host, port)") from None
    if type(host) is not str or host not in LOOPBACK or type(port) is not int or not 0 < port < 65536:
        raise ValueError("FD-A-1 offline boundary: only a loopback fixture endpoint may be bound")
    return (host, port)


class SealedAssetAdapter:
    """The reference sealed entry point, unchanged (f3_transport is byte-identical to reference v2 deadline_get).

    FD-A-1 offline boundary (OFC-133 A-G1): external transport is disabled. get() refuses BEFORE any DNS or connect
    unless a loopback fixture endpoint was bound at construction; when bound, f3_transport's own resolver is pointed
    at that endpoint for the duration of the call only. Lifting this boundary is an Authority B decision."""

    def __init__(self, credential_headers, tls_floor="TLSv1.2", *, local_endpoint=None):
        self._endpoint = None if local_endpoint is None else _validated(local_endpoint)     # snapshot (OFC-134)
        self._headers = dict(credential_headers)
        self.tls_floor = tls_floor
        self.calls = 0

    @property
    def local_endpoint(self):
        return self._endpoint

    def __repr__(self):
        return "SealedAssetAdapter(<credentials withheld>)"

    def get(self, stop):
        if self._endpoint is None:
            raise ValueError("FD-A-1 offline boundary: no loopback fixture endpoint bound; external DNS/connect refused")
        host, port = _validated(self._endpoint)                                # revalidated before any I/O
        remaining = (stop - time.monotonic_ns()) / 1e9
        if remaining <= 0 or not _BOUNDARY.acquire(timeout=remaining):        # bounded by the same deadline
            raise ValueError("FD-A-1 offline boundary busy or deadline reached; no I/O attempted")
        try:
            self.calls += 1
            saved = f3_transport.system_resolver
            f3_transport.system_resolver = lambda h, p: [(host, port)]
            try:
                return f3_transport.alpaca_asset_get(self._headers, stop, tls_floor=self.tls_floor)
            finally:
                f3_transport.system_resolver = saved
        finally:
            _BOUNDARY.release()


class F3OperationalEngine(F3FixtureEngine):
    ADAPTERS = (SealedAssetAdapter,)


@contextlib.contextmanager
def f3_invocation(policy, broker, market, state_root, report_path, credential_headers, *, home, monotonic,
                  d11r=False, execution_fixture=False, tls_floor="TLSv1.2", local_endpoint=None):
    if type(broker) is not StubBroker:
        raise GovernanceRefusal(["FD-A-1: only the synthetic StubBroker is authorized; no real broker client"])
    adapter = SealedAssetAdapter(credential_headers, tls_floor, local_endpoint=local_endpoint)   # validated first
    authority = state_lock = None
    try:
        acct = broker.get_account()
        authority = BD.acquire_authority(home)
        verifier = BD.bind_execution(home, state_root, report_path,
                                     acct.get("id") if isinstance(acct, dict) else None)
        d = state_dir_for(state_root, STATE_SOURCE)
        state_lock = acquire_lock(d)
        _AUTHORITY_LOCKS[state_lock] = authority
        private = Path(d) / "f3_private_provenance"
        private.mkdir(mode=0o700, exist_ok=True)
        engine = F3OperationalEngine(
            Ledger(Fraction(0)), Journal(os.path.join(d, "journal.jsonl")), broker, policy, market,
            adapter=adapter,
            binding_check=lambda: not verifier(broker.get_account()),
            monotonic=monotonic, d11r=d11r, execution_fixture=execution_fixture, provenance_dir=private)
        engine.journal.append("ACCOUNT_BINDING_CHECK", {"outcome": "PASS"})        # outcome only (FD-2)
        engine.resume_authority()
    except BD.BindingRefused as e:
        _release(state_lock, authority)
        raise GovernanceRefusal(e.failures + ["(CX-02 private account binding)"]) from None
    except BaseException:
        _release(state_lock, authority)
        raise
    try:
        yield engine
    finally:
        _release(state_lock, authority)


def _release(state_lock, authority):
    if state_lock:
        release_lock(state_lock)                                       # releases the authority lock with it
    else:
        BD.release_authority(authority)
