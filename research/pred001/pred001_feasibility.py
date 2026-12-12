"""PRED-001A: descriptive OP01 feasibility, not predictive validation. Stdlib only."""
import json, sys, hashlib, math, bisect, statistics, collections
from datetime import datetime, timezone
from pathlib import Path

def ts(s): return datetime.fromisoformat(s.replace('Z','+00:00')).timestamp()
def sgn(x,band=0): return 1 if x>band else -1 if x< -band else 0

def analyze(path):
    syms=('BTC-USD','ETH-USD','SOL-USD'); counts=collections.Counter(); q={s:[] for s in syms}; m={s:[] for s in syms}; hb={s:[] for s in syms}; seen={s:set() for s in syms}; dup=collections.Counter(); bad=collections.Counter(); start=end=None
    with path.open(encoding='utf-8') as f:
        for line in f:
            r=json.loads(line); b=json.loads(r['body']) if isinstance(r['body'],str) else r['body'];
            if not isinstance(b,dict): counts['inventory']+=1; continue
            typ=b.get('type'); counts[typ]+=1
            if typ not in ('match','ticker','heartbeat','last_match'): continue
            t=ts(r['received']); start=t if start is None else min(start,t);end=t if end is None else max(end,t)
            s=b.get('product_id')
            if s not in syms: continue
            if typ=='heartbeat': hb[s].append((t,int(b['last_trade_id'])));continue
            if typ=='last_match': continue
            e=ts(b['time']); lag=t-e
            if typ=='match':
                id=int(b['trade_id'])
                if id in seen[s]: dup[s]+=1;continue
                seen[s].add(id)
                if not 0<=lag<=5 or b['side'] not in ('buy','sell'): bad[s,'match']+=1;continue
                v=float(b['price'])*float(b['size']);m[s].append((t,v if b['side']=='sell' else -v,id))
            else:
                bid,ask,bs,az=(float(b[k]) for k in ('best_bid','best_ask','best_bid_size','best_ask_size'))
                if not 0<=lag<=5 or not 0<bid<=ask or min(bs,az)<0 or bs+az<=0:bad[s,'ticker']+=1;continue
                q[s].append((t,e,(bid+ask)/2,(bs-az)/(bs+az)))
    rows=[]; diagnostics={}
    # Fixed UTC minute grid at :30; 30s feature lookback, 60s endpoint. No thresholds fitted.
    first=math.ceil((start+30-30)/60)*60+30
    for s in syms:
        q[s].sort();m[s].sort(); times=[x[0] for x in q[s]]; ids=sorted(seen[s]); missing=ids[-1]-ids[0]+1-len(ids) if ids else None
        # Heartbeat edge gaps are not included in the internal ID gap measure.
        diagnostics[s]={'valid_tickers':len(q[s]),'valid_matches':len(m[s]),'duplicates':dup[s],'internal_missing_trade_ids':missing,'invalid_tickers':bad[s,'ticker'],'invalid_matches':bad[s,'match'],'heartbeats':len(hb[s])}
        def snap(t):
            i=bisect.bisect_right(times,t)-1
            if i<0:return None
            x=q[s][i];return x if 0<=t-x[0]<=5 and 0<=t-x[1]<=5 else None
        for t in range(int(first),int(end-60)+1,60):
            a,b,c=snap(t-30),snap(t),snap(t+60)
            flow=[x[1] for x in m[s] if t-30<x[0]<=t]
            if not a or not b or not c or not flow:continue
            f=sum(flow)/sum(map(abs,flow)); mom=10000*(b[2]/a[2]-1); ret=10000*(c[2]/b[2]-1)
            rows.append(dict(symbol=s,utc=datetime.fromtimestamp(t,timezone.utc).isoformat(),flow=f,depth=b[3],momentum_bp=mom,future_bp=ret,outcome=sgn(ret,1),flow_sign=sgn(f),depth_sign=sgn(b[3]),momentum_sign=sgn(mom,1),agreement_sign=sgn(f) if sgn(f)==sgn(b[3]) else 0,split='early' if t<first+7*60 else 'late'))
    out={'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'counts':dict(counts),'start':start,'end':end,'diagnostics':diagnostics,'rows':rows}
    for s in syms:
        print(s,diagnostics[s]); rr=[r for r in rows if r['symbol']==s];print('N',len(rr),'outcomes',collections.Counter(r['outcome'] for r in rr))
        for key in ('flow_sign','depth_sign','momentum_sign','agreement_sign'):
            z=[r for r in rr if r[key]!=0]; print(key,'coverage',len(z),'hits',sum(r[key]==r['outcome'] for r in z),'late',[(r[key],r['outcome']) for r in z if r['split']=='late'])
        print('always up/down',sum(r['outcome']==1 for r in rr),sum(r['outcome']==-1 for r in rr),'late n',sum(r['split']=='late' for r in rr))
    return out
if __name__=='__main__':
    result=analyze(Path(sys.argv[1]));Path(sys.argv[2]).write_text(json.dumps(result,indent=2))
