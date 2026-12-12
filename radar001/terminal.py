"""RADAR-001. Default offline. Paper requires an independently released FD-TRIP."""
import argparse
from fractions import Fraction as F
import json
from pathlib import Path
import re
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'harness'))
from sl_pt_001i import lifecycle as life, operational, radar
from sl_pt_001i.broker import StubBroker
from sl_pt_001i.journal import Journal
from sl_pt_001i.ledger import Ledger
from radar001.feed import Feed, demo, recording, bb

FEE = F(str(radar.TAKER_BPS))/10000
BTC = 'BTC-USD'


def require(ok, why):
    if not ok:
        raise ValueError(why)


def budget(value):
    require(re.fullmatch(r'(?:[0-9]{1,2}(?:\.[0-9]{1,2})?|\.[0-9]{1,2})', value.strip()),
            'Enter a positive dollar amount in cents, e.g. 0.10')
    risk = F(value)
    require(0 < risk < 15, 'Loss must be positive and below the reservation cap')
    return risk


def plan(p, risk, policy):
    # Quantity is fixed by the kernel's first-contact minimum. Never resize a sealed proposal.
    q, limit, step = p.q, p.L, policy.price_increment
    require(p.side=='BUY' and q>0 and limit>0 and 0<risk<q*limit, 'Invalid size or loss')
    require(q == life.first_contact_quantity(p.quote,limit,policy) and
            p.R == life.reservation_for(q,limit,policy) and p.R <= min(15,policy.max_buy_reservation),
            'Unapproved size or reservation')
    cost = q*limit*(1+FEE)
    net_unit = q*(1-FEE)
    stop = life.ceil_to((cost-risk)/net_unit,step)
    loss = cost - net_unit*stop
    target = life.ceil_to((cost+loss*F(3,2))/net_unit,step)
    gain = net_unit*target-cost
    friction = cost-net_unit*p.quote.bid
    require(0 < stop < p.quote.bid and 0 < loss <= risk and target > limit,
            'Loss budget cannot cover spread, fees and one price step')
    sellable = life.floor_to(q*(1-policy.f_res),policy.qty_increment)
    require(sellable*stop >= policy.exit_cost_floor and sellable>=policy.min_order_size,
            f'Stop below exit floor. With this quantity use a budget above ${float(friction):.4f} '
            f'and at most about ${float(cost-net_unit*policy.exit_cost_floor/sellable):.4f}.')
    return dict(quantity=q,limit=limit,notional=q*limit,reserved=p.R,risk=risk,
                stop=stop,target=target,friction=friction,loss=loss,gain=gain,
                breakeven_pct=100*loss/(loss+gain))


def key():
    if sys.platform=='win32':
        import msvcrt
        if sys.stdin.isatty():
            return msvcrt.getwch().upper() if msvcrt.kbhit() else ''
        raise ValueError('Use an interactive Windows console')
    import select
    if select.select([sys.stdin],[],[],0)[0]:
        line=sys.stdin.readline()
        return line.strip().upper() if line else 'Q'
    return ''


def fresh(q, now):
    require(0<q.bid<q.ask and 0<=now-q.t_ns<=bb.STALE*life.NS, 'Invalid or stale quote')


def crossing(bid, levels):
    if bid >= levels['target']:
        return 'target-triggered'
    if bid <= levels['stop']:
        return 'stop-triggered'
    return 'discretionary'


class Panel:
    def __init__(self, folder, risk, read=input, poll=key, pause=time.sleep):
        self.folder,self.risk,self.read,self.poll,self.pause=folder,risk,read,poll,pause
        self.levels = None
        self.reason = None

    def log(self,event,**fields):
        with (self.folder/'session.jsonl').open('a',encoding='utf8') as f:
            print(json.dumps(dict(at=bb.utc(),event=event,**fields),default=str),file=f)

    def bind(self,engine,market):
        self.eng,self.market=engine,market
        self.initial=engine.ledger.cash
        self.paper=type(engine.broker) is not StubBroker
        if self.paper:
            from sl_pt_001i.p21_paper import P21PaperEngine, AlpacaPaperBroker
            require(type(engine) is P21PaperEngine and type(engine.broker) is AlpacaPaperBroker,
                    'Only the governed Alpaca Paper composition is allowed')
        require(not self.paper or (getattr(engine,'scope',None)=='trip' and engine.send_released
                                   and engine.renewed), 'FD-TRIP is not released')

    def guard(self,p):
        e=self.eng
        fresh(p.quote,e.clock())
        require(e.authority=='ACTIVE' and not e.ambiguous and not e.ledger.halted
                and not e.foreign_positions and e.broker.list_open_orders()==[]
                and all(o['state']=='TERMINAL' for o in e.orders.values()),
                'Account unresolved or outstanding order. No cancel, replacement or second exit.')
        if p.side=='BUY':
            require(not e.orders and e.exposure_state()=='FLAT' and e.ledger.held_btc==0
                    and e.ledger.cash>=max(2700,e.policy.equity_buy_gate)
                    and e.ledger.cash_available>=p.R,'Entry requires flat resolved account and adequate equity')
        else:
            require(self.reason and p.side=='EXIT' and e.exit_candidate()
                    and 0<p.q<=e.ledger.btc_available and not any(
                        o['body']['side']=='sell' for o in e.orders.values()),
                    'Exit unavailable, duplicate or oversized')
        fresh(p.quote,e.clock())

    def confirm(self,p):
        try:
            self.guard(p)
            print('Proposal bid/ask', life.S(p.quote.bid), life.S(p.quote.ask),
                  'quote UTC', bb.utc(p.quote.t_ns/life.NS))
            if p.side=='BUY':
                self.levels=d=plan(p,self.risk,self.eng.policy)
                self.log('plan',proposal=p.proposal_id,**d)
                print(f"BTC/USD BUY limit IOC  {life.S(p.q)} BTC @ ${life.S(p.L)}  "
                      f"size ${float(d['notional']):.4f}  reserved ${float(p.R):.2f}")
                print(f"Stop bid ${float(d['stop']):.9f}  target bid ${float(d['target']):.9f}  "
                      f"loss budget ${float(self.risk):.2f}")
                print(f"Estimated immediate friction ${float(d['friction']):.4f} (spread + 25 bp/side). "
                      f"At levels -${float(d['loss']):.4f} / +${float(d['gain']):.4f}.")
                print(f"Break-even {float(d['breakeven_pct']):.2f}% under two exact exits. No win forecast.")
                print("Manual levels only. NO active protection. Gaps, fees or nonfills can exceed your budget.")
            else:
                net=self.eng.ledger.cash-self.initial+p.q*p.L*(1-FEE)
                if self.paper:
                    spent=sum(v[3]*v[4] for v in self.eng.ledger.events if v[0]=='FILL')
                    net=p.q*p.L*(1-FEE)-spent
                print(f"BTC/USD SELL limit IOC  {life.S(p.q)} BTC @ ${life.S(p.L)}  {self.reason}  "
                      f"estimated cash change at limit ${float(net):+.5f}")
                self.log('exit_request',requested_by='founder',reason=self.reason,proposal=p.proposal_id,qty=p.q,limit=p.L)
            typed=self.read(f"Type {p.approval_token} to confirm {'BUY' if p.side=='BUY' else 'SELL'} or Enter to decline: ")
            if typed.strip()!=p.approval_token:
                self.log('declined',side=p.side)
                return None
            self.guard(p)
            self.log('confirmed',side=p.side,proposal=p.proposal_id,reason=self.reason)
            return typed
        except (ValueError,EOFError,KeyboardInterrupt,OSError) as exc:
            print('REFUSED',exc)
            self.log('refused',why=str(exc))
            return None

    def monitor(self):
        e=self.eng
        if not self.levels or e.ambiguous or not e.exit_candidate():
            return False
        buys=[ev for ev in e.ledger.events if ev[0]=='FILL']
        spent=sum(ev[3]*ev[4] for ev in buys)
        if not spent:
            print('No verified entry fills. HOLD')
            return False
        if self.reason and not self.paper:
            self.market.advance(1)
        self.reason=None
        print('Verified buy',life.S(sum(ev[3] for ev in buys)),'BTC. Sellable inventory subject to reconciliation.')
        print('Distances are USD per BTC. Move is since previous update.')
        print('[S] SELL NOW   Manual confirmation required. No active protection.')
        previous=None
        while True:
            if self.paper and e.clock()>=e.deadlines['EXIT']:
                print('Exit window expired. Check residual immediately.')
                return False
            if not self.paper and self.market.pending is None:
                print('Replay ended.')
                return False
            try:
                q=self.market.quote()
                fresh(q,e.clock())
                qty=e.ledger.btc_available
                # Estimate entry fees once even when broker posting is delayed.
                expected_qty=min(qty,sum(ev[3] for ev in buys)*(1-FEE))
                pnl=expected_qty*q.bid*(1-FEE)-spent if self.paper else e.ledger.cash-self.initial+qty*q.bid*(1-FEE)
                up=self.levels['target']-q.bid
                down=q.bid-self.levels['stop']
                spread=10000*(q.ask-q.bid)/q.mid
                change=float(10000*(q.bid/previous-1)) if previous else None
                previous=q.bid
                move=f'{change:+.1f}bp' if change is not None else 'n/a'
                self.log('observation',quote_ns=q.t_ns,bid=q.bid,ask=q.ask,qty=qty,move_bp=change,
                         pnl=pnl,to_target=up,to_stop=down,spread_bp=spread)
                print(f"BTC/USD {float(q.bid):.5f}/{float(q.ask):.5f}  spread {float(spread):.2f}bp move {move}  "
                      f"net est ${float(pnl):+.4f}  target gap ${float(up):+.5f}  "
                      f"stop cushion ${float(down):+.5f}  {crossing(q.bid,self.levels)}  [S]",flush=True)
            except (ValueError,OSError,KeyError) as exc:
                print('Quote unavailable, no SELL until fresh:',exc)
                q=None
            action=self.poll()
            if action=='S' and q:
                self.reason=crossing(q.bid,self.levels)
                return True
            if not self.paper:
                if action=='Q':
                    return False
                self.market.advance(1)
            self.pause(1)

    def outcome(self,result):
        for ev in self.eng.ledger.events:
            if ev[0]=='FILL':
                self.log('fill',order=ev[1],fill_id=ev[2],quantity=ev[3],price=ev[4])
        remaining=self.eng.ledger.held_btc
        delta=self.eng.ledger.cash-self.initial
        self.log('runner',events=result['log'])
        for event in result['log']:
            if len(event)>1 and event[1] in ('REFUSED','NO_PROPOSAL','DECLINED'):
                print(*event)
        self.log('outcome',milestone=result['milestone'],buy=result['filled_buy_btc'],
                 sell=result['filled_exit_btc'],residual=remaining,cash_change=delta,
                 exit_reason=self.reason if F(result['filled_exit_btc']) else None)
        print(result['milestone'],'filled BTC buy',life.S(F(result['filled_buy_btc'])),'sell',life.S(F(result['filled_exit_btc'])),
              'remaining',life.S(remaining),f'cash change ${float(delta):+.5f}')
        if remaining:
            print('RESIDUAL POSITION. No automatic orders. Verify account before further action.')


def simulate(feed,panel,broker=None):
    require(feed.focus==BTC,'BTC/USD only')
    pol=life.FirstContactPolicy(max_buy_reservation=F(15),freshness_s=5,
                                min_order_size=F('0.00001676'),qty_increment=F('1e-9'),
                                price_increment=F('1e-9'))
    broker=broker or StubBroker(3000,fee_rate=FEE)
    require(type(broker) is StubBroker,'Simulation requires StubBroker')
    journal=Journal(panel.folder/'orders.jsonl')
    require(not journal.records,'Existing journal refused')
    eng=life.Engine(Ledger(3000),journal,broker,pol,feed.clock,feed.bar_t)
    eng.resume_authority()
    panel.bind(eng,feed)
    result=operational.run_mode_a(eng,feed,panel.confirm,max_entry_attempts=1,
                                  max_exit_attempts=10,manual_exit=panel.monitor)
    panel.outcome(result)
    return result


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--raw',type=Path,help='ORC raw.jsonl replay')
    parser.add_argument('--out',type=Path,required=True)
    parser.add_argument('--trip',nargs=argparse.REMAINDER,help='separately released manual trip arguments')
    args=parser.parse_args()
    args.out.mkdir(exist_ok=False)
    paper=args.trip is not None
    require(not paper or (args.raw and args.trip),'No synthetic trip or missing release arguments')
    print('FD-TRIP | historical screen only, paper reprice required' if paper else
          'OFFLINE | simulated time and fills | no account connection')
    if not paper:
        print('Replay pauses at confirmation prompts. Recorded quotes are not current.')
    feed=Feed(recording(args.raw) if args.raw else demo())
    panel=Panel(args.out,None)
    picks=feed.screen()
    panel.log('screen',mode='trip' if paper else 'simulation',source=args.raw or 'synthetic',
              universe=len(feed.rows),candidates=picks)
    print('Rank heuristic only | move and spread in bp | top depth USD | observed trades')
    for i,r in enumerate(picks,1):
        print(f"{i} {r['symbol']:<13} {r['score']:+7.2f}  {r['move_bp']:+7.2f}  "
              f"{r['spread_bp']:6.2f}  ${r['depth_usd']:10.2f}  {r['trades']:5}  "
              f"{'BTC route' if r['symbol']==BTC else 'observe only'}")
    if not picks:
        print('No candidates with fresh, continuous observations.')
        return 0
    choice=input('Candidate number (Enter to pass): ').strip()
    if not choice:
        return 0
    require(choice in [str(i+1) for i in range(len(picks))],'Invalid candidate number')
    row=picks[int(choice)-1]
    feed.focus=row['symbol']
    panel.log('selection',candidate=row)
    print(feed.focus,'bid/ask',row['bid'],row['ask'],'at',row['quote_utc'])
    if feed.focus!=BTC:
        print('Observation only. The governed execution symbol is BTC/USD.')
        for _ in range(30):
            if not feed.advance(1):
                break
            try:
                q=feed.quote()
            except ValueError:
                continue
            panel.log('observation',symbol=feed.focus,quote_ns=q.t_ns,bid=q.bid,ask=q.ask)
            print(row['symbol'],bb.utc(feed.now),float(q.bid),float(q.ask))
        return 0
    panel.risk=budget(input('Acceptable dollar loss (example 0.10): '))
    if paper:
        # Selection is historical context only. Reprice in the bound paper venue.
        require(sys.stdin.isatty(), 'Paper requires interactive input')
        print('Recorded screen only. The paper engine requires a new BTC/USD quote and account checks.')
        require(feed.focus == BTC and panel.risk < 15, 'BTC/USD only')
        from sl_pt_001i import p21_paper
        return p21_paper.main(['trip',*args.trip],radar=panel)
    result=simulate(feed,panel)
    return 0 if result['milestone'] in ('ROUND_TRIP_COMPLETED','NO_ENTRY') else 2


if __name__=='__main__':
    try:
        sys.exit(main())
    except (ValueError,life.GovernanceRefusal,OSError,StopIteration,EOFError,KeyboardInterrupt) as exc:
        sys.exit(f'HOLD {type(exc).__name__} {exc}. Check journal and any residual. No retry.')
