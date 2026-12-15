import json, hashlib, statistics, csv
from pathlib import Path
import numpy as np
def read(k): return json.loads(Path('run/'+k+'.json').read_text())
ledger=read('ledger')
models=['M3','M4','M4x']
runs=['A1','B1','B2','C1','C2','D1']
rows={}
def pred(k):
    b=Path('run/'+k+'.bin').read_bytes()
    assert hashlib.sha256(b).hexdigest()==rows[k]['sha256'] and len(b)==19800*8
    return np.frombuffer(b,dtype='<f8')
for rec in ledger[1:]:
    k=rec['tag']
    r=rows[k]=read(k)
    r['peak']=max(r['rss'],rec['peak'])
    assert not rec['exit'] and not rec['guard'] and rec['elapsed']<10800 and rec['wall']<2700
    if r['status']==0:
        ref='A1'+k[2:]
        if ref in rows and rows[ref]['status']==0:
            diff=np.abs(pred(k)-pred(ref))
            r.update(max_abs_vs_A=float(diff.max()),mean_abs_vs_A=float(diff.mean()),
                relative_error=abs(r['objective']-rows[ref]['objective'])/rows[ref]['objective'],
                speedup=rows[ref]['seconds']/r['seconds'])
with open('fits.csv','w') as f:
    w=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for r in rows.values() for k in r)),lineterminator='\n')
    w.writeheader()
    w.writerows(rows.values())
assert len(rows)==18 and all(r['status']==0 for r in rows.values()),'HOLD'
delta={a:rows[a+'M3']['mae']-rows[a+'M4']['mae'] for a in runs}
def spread(v): return max(v)-min(v)
width={m:spread([rows[a+m]['mae'] for a in runs]) for m in models}
e5=max(width.values())<=.01 and spread(delta.values())<=.02
arms={}
for arm in 'ABCD':
    tags=[a for a in runs if a.startswith(arm)]
    q=[rows[a+m] for a in tags for m in models]
    secs={m:statistics.median(rows[a+m]['seconds'] for a in tags) for m in models}
    t=secs['M4x']
    d=arms[arm]=dict(seconds=secs,speedup={m:rows['A1'+m]['seconds']/secs[m] for m in models},
        hours=t*1816/3600,peak=max(r['peak'] for r in q),worst_rel=max(r['relative_error'] for r in q))
    if arm in 'BC':
        d['gates']=dict(E1=all(pred(tags[0]+m).tobytes()==pred(tags[1]+m).tobytes() for m in models),
            E2=d['worst_rel']<=1e-9,E3=t<=47 and d['speedup']['M4x']>=10,
            E4=d['peak']<=1e9,E5=e5)
passing=[a for a in 'BC' if all(arms[a]['gates'].values())]
result=dict(delta=delta,delta_spread=spread(delta.values()),mae_spread=width,arms=arms,
            recommendation=min(passing,key=lambda a:arms[a]['hours']) if passing else 'HOLD')
Path('results.json').write_text(json.dumps(result,indent=2)+'\n')
