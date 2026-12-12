"""Single-account, offline inventory. No credentials or transport."""
from dataclasses import dataclass
from fractions import Fraction as F
import re
from sl_pt_001i import lifecycle as life, radar, paper_pair


@dataclass(frozen=True)
class PairPolicy(life.FirstContactPolicy):
    max_order_size: str = ''
    asset_id: str = ''


def inventory(snapshot):
    account = snapshot['account']
    cash, equity = F(str(account['cash'])), F(str(account['equity']))
    floor = max(F(2700), F(str(account['equity_floor'])))
    if not (snapshot['paper'] is True and account['status']=='ACTIVE'
            and account['crypto_status']=='ACTIVE' and account['trading_blocked'] is False
            and account['account_blocked'] is False and account['resolved'] is True
            and snapshot['positions']==[] and snapshot['open_orders']==[]
            and cash == equity >= floor):
        raise ValueError('Paper snapshot must be resolved, unblocked, flat, cash-only and above the equity gate')
    assets = snapshot['assets']
    eligible = set(radar.discover_universe(assets)[0])
    allowed = set(snapshot['eligible_symbols'])
    policies = {}
    seen = set()
    for asset in assets:
        sym = asset['symbol']
        if not re.fullmatch('[A-Z0-9]{1,32}/USD',sym):
            continue
        if sym in seen:
            raise ValueError('Duplicate asset '+sym)
        seen.add(sym)
        if sym not in eligible or sym not in allowed or asset.get('tradable') is not True or asset.get('limit_ioc') is not True:
            continue
        try:
            aid = asset.get('id','')
            if aid:
                paper_pair.pair(sym,aid)
            if asset.get('fractionable') is not True:
                aid = ''
            mn,qty,px,buy,sell = [F(str(asset[k])) for k in
                ('min_order_size','min_trade_increment','price_increment','buy_floor_usd','sell_floor_usd')]
            maximum = life.S(F(str(asset['max_order_size']))) if 'max_order_size' in asset else ''
            if min(mn,qty,px,buy,sell)<=0 or (maximum and F(maximum)<mn):
                continue
            for n in (mn,qty,px,buy,sell):
                life.S(n)
        except (ValueError,ZeroDivisionError,KeyError):
            continue
        policies[sym.replace('/','-')] = PairPolicy(max_order_size=maximum, asset_id=aid,
            symbol=sym, min_order_size=mn, qty_increment=qty, price_increment=px,
            buy_cost_floor=max(buy,F('10.03')), exit_cost_floor=max(sell,F('10.03')),
            max_buy_reservation=F(15), equity_buy_gate=floor, freshness_s=5,
            frozen_from='RADAR-001-C1 offline asset snapshot')
    return cash,policies
