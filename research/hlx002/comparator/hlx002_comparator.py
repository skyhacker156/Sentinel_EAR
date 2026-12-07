import json
import os
from decimal import Decimal as D
from fractions import Fraction as F

G, CENT, MIN, QMIN = map(D, ('1e-9', '.01', '10.03', '.000022733'))
BOUND = D('.000050')


def grid(x, step=G, up=True):
    n = F(x) / F(step)
    k = -(-n.numerator // n.denominator) if up else n.numerator // n.denominator
    return D(k) * step

def reserve(q, p):
    return grid(F(q) * F(p) * F('1.0025'), CENT)


def run(venue, clock, approval, path, trip, release):
    def record(event, **data):
        with open(path, 'a', encoding='utf-8') as f:
            f.write(json.dumps(dict(event=event, trip=trip, **data), default=str) + '\n')
            f.flush()
            os.fsync(f.fileno())

    def stop(reason):
        record('STOP', reason=reason)
        return reason

    def quote():
        bid, ask, stamp = venue.quote()
        if not (0 < bid <= ask and 0 <= clock.now() - stamp <= 15):
            raise ValueError('QUOTE_INVALID')
        return bid, ask, stamp

    def send(side, q, p, deadline, stamp):
        if q < QMIN or F(q) * F(p) < F(MIN) or (side == "BUY" and reserve(q, p) > 15) or clock.now() >= deadline:
            return None
        proposal = (trip, side, q, p, deadline)
        issued = clock.now()
        token = approval.request(proposal)
        now = clock.now()
        if not issued <= now < min(issued + 90, deadline):
            return None
        if not approval.consume(token, proposal, now):
            return None
        record('INTENT', side=side, quantity=q, limit=p, deadline=deadline)
        if not now <= clock.now() < min(now + 10, issued + 90, deadline) or clock.now() - stamp > 15:
            return None
        try:
            venue.submit(trip, side, q, p)
        except Exception:
            pass
        while clock.now() < deadline:
            result = venue.outcome(trip, side)
            if result is not None:
                record('OUTCOME', side=side, filled=result)
                if not 0 <= result <= q:
                    raise ValueError('INVALID_FILL')
                return result
            clock.sleep(min(1, deadline - clock.now()))
        raise ValueError('UNKNOWN_' + side)

    def stable(deadline):
        previous = None
        for _ in range(6):
            if clock.now() >= deadline:
                break
            current = venue.balances()
            if current == previous:
                return current
            previous = current
            if clock.now() + 10 >= deadline:
                break
            clock.sleep(10)
        raise ValueError('BALANCE_UNSTABLE')

    try:
        with open(path, 'x', encoding='utf-8') as f:
            f.write(json.dumps(dict(event='START', trip=trip)) + '\n')
            f.flush()
            os.fsync(f.fileno())
        parent = os.open(os.path.dirname(os.path.abspath(path)), os.O_RDONLY) if os.name != "nt" else None
        try:
            if parent is not None: os.fsync(parent)
        finally:
            if parent is not None: os.close(parent)
    except FileExistsError:
        with open(path, encoding='utf-8') as f:
            return 'RESTART_NO_SEND', f.read()
    try:
        if clock.now() < release or venue.balances() != (D(0), D(0), D(3000), False) or venue.pending():
            return stop('START_REFUSED')
        bid, ask, stamp = quote()
        p = grid(F(ask) * F('1.0005'))
        stressed = grid(F(bid) * F('.998') * F('.99'), up=False)
        if stressed <= 0:
            return stop('SIZING_REFUSED')
        modeled = max(BOUND + G, grid(F(MIN) / F(stressed)))
        q = grid(max(F(BOUND), F(MIN) / F(p), F(modeled) / F('.9975')))
        if reserve(q, p) > 15:
            return stop('CAP_REFUSED')
        filled = send('BUY', q, p, release + 300, stamp)
        if filled is None:
            return stop('BUY_REFUSED')
        end = release + 1500
        target = grid(F(clock.now() + 120 - 5), D(60)) + 5
        clock.sleep(max(0, min(target, end) - clock.now()))
        total, available, cash, other = stable(end)
        if other or venue.pending():
            return stop('UNRESOLVED')
        if filled and total:
            bid, _, stamp = quote()
            sold = send('SELL', grid(min(filled, available), up=False), grid(F(bid)*F('.998'), up=False), end, stamp)
            if sold is None:
                return stop('SELL_REFUSED')
            total, _, _, other = stable(end)
        return stop('FLAT' if total == 0 and not other and not venue.pending() else 'NOT_FLAT')
    except Exception as e:
        return stop('ERROR:' + str(e))
