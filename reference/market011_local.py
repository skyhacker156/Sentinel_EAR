"""MARKET-011. Offline exploratory matched quote comparison, 2026-12-17."""
from pathlib import Path
import hashlib, gzip, json, sys, tempfile, zipfile, os

COMMIT = '2249ae4d510c3d880dabd196a44aaa7c5fe626ad'
MANIFEST = 'a1bab5a1d843266f94f760b86738f48f6edcb416ed0b5b43a5ba92c7660f5045'
SEAL = '5960405711b100df8290310d11e7f31a77cc7886fe20fa816a9e7ccf30e45390'

def sha(data):
    return hashlib.sha256(data).hexdigest()

def stage(source, tmp):
    with zipfile.ZipFile(source) as z:
        def get(name):
            hits=[a for a in z.namelist() if a==name or a.endswith('/'+name)]
            if len(hits)!=1:
                raise SystemExit('STOP: missing or ambiguous '+name)
            return z.read(hits[0])
        manifest=get('MARKET-008-I-C1.sha256')
        if sha(manifest)!=MANIFEST:
            raise SystemExit('STOP: expected GitHub source ZIP '+COMMIT)
        for line in manifest.decode().splitlines():
            digest,name=line.split()
            data=get(name)
            if sha(data)!=digest:
                raise SystemExit('STOP: checksum mismatch '+name)
            if name.endswith('.py'):
                p=tmp/name
                p.parent.mkdir(exist_ok=True)
                p.write_bytes(data)

import bisect as bi
from statistics import mean, median
S=1000000
PIN='5bb842a862ca1a6d352adb417882aa5f1c67f86cd34ae4067ce703ce5c79a7c9'

def path(sym,t,side,state):
    q=state(sym,t)
    if q['state']!='USABLE' or sym.halt_overlaps(t,t+S): return None
    sign=1 if side=='ask' else -1
    i=bi.bisect_right(sym.qt,t)
    peak=0
    while i<len(sym.qt) and sym.qt[i]<=t+S:
        u=sym.qt[i]
        v=state(sym,u)
        if v['state']!='USABLE': return None
        peak=max(peak,sign*(v[side]-q[side])*10000/q['mid'])
        i=bi.bisect_right(sym.qt,u)
    return peak

def summarize(rows):
    good=[r for r in rows if None not in r[1:3]]
    result=dict(matched=len(rows),usable=len(good),case_missing=sum(r[1] is None for r in rows),
                control_missing=sum(r[2] is None for r in rows))
    if not good: return result
    x,y,gap,ac,bc=zip(*(r[1:] for r in good))
    result.update(median_gap_s=median(gap),mean_prior_5s_updates=[mean(ac),mean(bc)],
                  median_peak_bp=[median(x),median(y)],mean_paired_peak_delta_bp=mean(a-b for a,b in zip(x,y)))
    for k in (2,5,10):
        p=sum(a>=k for a in x);q=sum(b>=k for b in y)
        result[str(k)+'bp']=dict(case=p,control=q,delta_pp=100*(p-q)/len(x),
             case_only=sum(a>=k>b for a,b in zip(x,y)),control_only=sum(b>=k>a for a,b in zip(x,y)))
    return result

def match(cases,pool,ctx,state,activity):
    used=set();pairs=[]
    for t,e in sorted(cases,key=lambda p:(p[0],p[1]['r'])):
        n=e['symbol'];sym=ctx.syms[n];q=state(sym,t)
        w=round(q['ask']-q['bid'],6)
        a=bi.bisect_left(sym.qt,t)-bi.bisect_left(sym.qt,t-5*S)
        L=pool.get((n,w),[])
        i=bi.bisect_left(L,(e['r']-S,))-1
        while i>=0:
            u,b=L[i];i-=1
            if u<t-900*S: break
            if activity and max(a+1,b+1)>2*min(a+1,b+1):continue
            if any((n,j) in used for j in range(u//S-1,u//S+2)):continue
            used.add((n,u//S))
            pairs.append((n,t,u,e['side'],a,b))
            break
    # Outcomes are read only after control assignment, with no rematching.
    rows=[(n,path(ctx.syms[n],t,s,state),path(ctx.syms[n],u,s,state),(t-u)/S,a,b)
          for n,t,u,s,a,b in pairs]
    return dict(all=summarize(rows),excluding_NVDA=summarize([r for r in rows if r[0]!='NVDA']),
                by_symbol={n:summarize([r for r in rows if r[0]==n]) for n in sorted(ctx.syms)})

def analyze(archive,frozen):
    from market002 import hist,census,alloc,recon
    from market002.engine import Replay
    if hist.verify_archive(str(archive))['seal']!=SEAL: raise SystemExit('STOP: archive seal')
    fx=hist.HistFixture(str(archive));rp=Replay(fx);rp._apply_until(fx.end)
    ctx=census.Context(rp,alloc.decision_window(fx))
    print('Archive verified. Reconstructing unsuppressed disturbances...',flush=True)
    raw,_=census.detect(ctx)
    pool={}
    for n,sym in ctx.syms.items():
        hits=sorted(e['r'] for d in ('D1','D2') for e in raw[d]['k4_f10']['widening'] if e['symbol']==n)
        j=bi.bisect_left(sym.qt,ctx.lo+60*S)
        while j<len(sym.qt) and sym.qt[j]<=ctx.hi:
            t=sym.qt[j];j=bi.bisect_right(sym.qt,t)
            h=bi.bisect_right(hits,t)
            if h and hits[h-1]>=t-60*S:continue
            if census.in_motivating(n,t) or not ctx.usable_update(n,j-1):continue
            if not ctx.baseline(n,t)['valid']:continue
            q=recon.quote_state(sym,t)
            if q['state']!='USABLE':continue
            b=bi.bisect_left(sym.qt,t)-bi.bisect_left(sym.qt,t-5*S)
            pool.setdefault((n,round(q['ask']-q['bid'],6)),[]).append((t,b))
    del raw
    out=dict(study='MARKET-011 exploratory',seal=SEAL,detections=PIN,script=sha(Path(__file__).read_bytes()),
             primary='5bp outward on same side from anchor within 1s, scaled by anchor midpoint',
             matching='nearest earlier update before detection by >1s, within 900s of recovery, same symbol and dollar spread, no primary widening either detector in preceding 60s including anchor; controls spaced apart',
             sensitivity='additional factor-two caliper on 1 + preceding 5s update count')
    for d,expected in [('D1',451),('D2',530)]:
        cases=[]
        for e in frozen['lists'][d]['k4_f10']['widening']['events']:
            if e['motivating_window']:continue
            delay=census.evolve(ctx,e)['first_recovery_s']
            if delay is not None:cases.append((e['r']+round(delay*S),e))
        if len(cases)!=expected:raise SystemExit('STOP: recovery count '+d)
        eligible=[(t,e) for t,e in cases if t+S<=fx.end and not census.in_motivating(e['symbol'],t)]
        out[d]=dict(recovered=len(cases),eligible=len(eligible))
        for flag,name in [(False,'primary'),(True,'activity_matched')]:
            res=match(eligible,pool,ctx,recon.quote_state,flag)
            out[d][name]=res
            print(d,name,res['all'],flush=True)
    return out

def main():
    if sys.version_info[:2]!=(3,12) or not sys.flags.isolated or not sys.flags.no_site:
        raise SystemExit('Use py -3.12 -I -S')
    base=Path.home()/'SentinelRuns'
    archive=base/'MARKET004_20261217_tyqog0jj'/'archive'
    src=next(Path(__file__).resolve().parent.glob('*2249ae4*.zip'),None)
    if not src:raise SystemExit('Place original 2249ae4 GitHub ZIP beside script')
    for file in base.glob('MARKET008_E_*/detections.json'):
        data=file.read_bytes()
        if sha(data)==PIN:break
    else:raise SystemExit('STOP: matching MARKET008 detections missing')
    with tempfile.TemporaryDirectory() as tmp:
        stage(src,Path(tmp));sys.path.insert(0,tmp)
        results=analyze(archive,json.loads(data))
    folder=Path(tempfile.mkdtemp(prefix='MARKET011_',dir=base))
    file=folder/'MARKET011_review.json'
    file.write_text(json.dumps(results,indent=2,allow_nan=False),encoding='ascii')
    print('Complete:',file,'SHA256',sha(file.read_bytes()))
    if os.name=='nt':os.startfile(str(folder))
if __name__=='__main__':main()
