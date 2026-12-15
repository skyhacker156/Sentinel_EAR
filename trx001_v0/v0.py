"""TRX-001 §13.1, synthetic only. Run once from a fresh output directory."""
import os, sys, time, json, hashlib, subprocess, platform
from pathlib import Path
import psutil

SEED = 987431620
LIMIT = 2700
CAP = 12_000_000_000
def save(path, obj):
    Path(path).write_text(json.dumps(obj, indent=2, sort_keys=True)+'\n', encoding='utf8')

def worker(prefix):
    import numpy as np, scipy
    from scipy import sparse as sp
    from scipy.optimize import linprog
    from scipy.optimize._highspy import _core
    from zoneinfo import ZoneInfo
    from datetime import datetime, timedelta
    from collections import Counter
    from math import exp
    from statistics import median
    from bisect import bisect_left
    import resource
    highs = '.'.join(str(getattr(_core,'HIGHS_VERSION_'+k)) for k in ('MAJOR','MINOR','PATCH'))
    versions = [platform.python_version(),np.__version__,scipy.__version__,highs,psutil.__version__]
    assert versions == ['3.12.16','2.3.5','1.17.0','1.8.0','7.2.2']
    start = time.monotonic()
    days = [datetime(2024,1,1)+timedelta(days=i) for i in range(366)]
    def minute(day, zone):
        return int(day.replace(tzinfo=ZoneInfo(zone)).timestamp()//60)
    bos, phx, noise = [np.random.Generator(np.random.PCG64(x))
                       for x in np.random.SeedSequence(SEED).spawn(3)]
    # Single outstanding reservation queue. Background jobs absorb capacity
    # interruptions. Reserved turns take a delay based on observed queue length.
    def background(rng):
        down = False
        for m in range(240,1410,5):
            if rng.random() < (.12 if down else .035):
                down = not down
            yield m, int(rng.integers(42,95) if down else rng.integers(0,12))

    host, place, pairs, labels = [], [], [], {}
    for day in days:
        base = minute(day,'America/New_York')
        west = minute(day,'America/Phoenix')
        for m,y in background(phx):
            place.append((west+m,west+m+y,None))
        events = [(base+m,base+m+y,None) for m,y in background(bos)]
        turns = []
        for j in range(220):
            m = 300 + (j*1040)//220 + int(bos.integers(0,4))
            r = int(bos.integers(2,46))
            carrier = 'C%02d'%int(bos.integers(0,13))
            key = f'BOS|{day.date()}|{carrier}|{j:03}|BOS|XXX|{m//60:02}{m%60:02}'
            turns.append((base+m-r,key,base+m,carrier,m//60))
        # Future unassigned targets all have s>t. No early gate-outs.
        for t,key,s,carrier,hour in sorted(turns):
            b = sum(a<t<=g for a,g,_ in events)
            r = s-t
            y = 7 + min(85,3*b) + (46-r)//4 + int(noise.integers(-7,8))
            assert 0<=y<=120 and r+y>=1
            events.append((s,s+y,key))
            if (day.month,day.day) not in {(1,1),(3,10),(11,3),(12,31)}:
                pairs.append((key,t,r,carrier,hour,day.isoweekday(),day.month,day.isocalendar().week))
                labels[key] = (y,b)
        host.extend(events)

    # With 0<=delay<=120, earlier schedules cannot enter H or C1.
    def accessor(events):
        events.sort(key=lambda z:(z[0],z[2] or ''))
        times = [e[0] for e in events]
        def view(t,exclude):
            left,right = (bisect_left(times,t+i) for i in (-480,60))
            return [(s,g if g<t else None) for s,g,k in events[left:right] if k!=exclude]
        return view
    local, remote = accessor(host), accessor(place)
    def flow(t,view):
        recent = [g-s for s,g in view if g is not None and g>=t-60]
        h = sum(max(0,g-s-15)*exp((g-t)/120) for s,g in view
                if g is not None and t-360<=g<t-60)
        return (median(recent) if len(recent)>=3 else 0,int(len(recent)<3),h)
    def build(pair,view,other):
        key,t,r,carrier,hour,dow,month,week = pair
        ages = [t-s for s,g in view if g is None and 1<=t-s<=120]
        demand = sum(t<=s<t+60 for s,g in view)+int(0<=r<=59)
        return (r,len(ages),sum(ages),demand,*flow(t,view),*flow(t,other),
                int(carrier[1:]),hour,dow,month,week)
    pairs.sort()
    assert len(pairs)==len(labels)==79640
    rows = [build(p,local(p[1],p[0]),remote(p[1],False)) for p in pairs]
    names = 'R B A D C1 thin H C1_PHX thin_PHX H_PHX carrier hour weekday month week'.split()
    x = {k:np.array(vals,dtype='<f8' if k in ('C1','H','C1_PHX','H_PHX') else '<i8')
         for k,vals in zip(names,zip(*rows))}
    y = np.array([labels[p[0]][0] for p in pairs],dtype='<i8')
    assert np.array_equal(x['B'],[labels[p[0]][1] for p in pairs])
    tr = x['week']%4!=0
    def digest(columns):
        h = hashlib.sha256()
        for name,col in columns.items():
            h.update(name.encode()+b'\0'+col.tobytes())
        return h.hexdigest()
    info = dict(versions=versions,seed=SEED,X=digest(x),Y=digest({'Y':y}),
                pair_order=hashlib.sha256('\n'.join(p[0] for p in pairs).encode()).hexdigest())
    del host,place,local,remote,pairs,rows,labels
    cols, keys = [], []
    def add(key,v,scale=True):
        v = np.asarray(v,dtype=float)
        if key!='intercept':
            a = v[tr]
            if a.min()==a.max(): return
            if scale: v=(v-a.mean())/a.std(ddof=0)
        cols.append(sp.csr_matrix(v[:,None]))
        keys.append(key)
    add('intercept',np.ones(len(y)),False)
    info['knots'] = {}
    for name,df in [('R',5),('B',8),('A',8),('D',4),('C1',4),('H',4)]:
        v = x[name].astype(float)
        use = tr & (x['thin']==0) if name=='C1' else tr
        if not use.any(): continue
        knots = np.unique(np.quantile(v[use],.05+.90*np.arange(df+1)/df,method='linear'))
        info['knots'][name]=knots.tolist()
        add(name,v)
        if len(knots)>=3:
            a,b=knots[-2:]
            for j,k in enumerate(knots[:-2]):
                add(name+':'+str(j),(np.maximum(v-k,0)**3-np.maximum(v-a,0)**3*(b-k)/(b-a)
                     +np.maximum(v-b,0)**3*(a-k)/(b-a))/(b-knots[0])**2)
        if name=='C1': add('thin',x['thin'],False)
    for i in (1,2,3): add('I'+str(i),x['B']*(x['hour']//6==i))
    # All generated cells must meet the direct-retention threshold.
    cells = np.array([f'C{c:02}|{h:02}' for c,h in zip(x['carrier'],x['hour'])])
    for key,v in [('cell',cells),('weekday',x['weekday']),('month',x['month'])]:
        freq = Counter(v[tr])
        if key=='cell': assert min(freq.values())>=20 and set(v)==set(freq)
        else: assert len(freq)==(7 if key=='weekday' else 12)
        ref = min(freq,key=lambda k:(-freq[k],k))
        for k in sorted(freq):
            if k!=ref: add(key+str(k),v==k,False)
    design = sp.hstack(cols,format='csr')
    train,test = design[tr],design[~tr]
    del cols,design
    n,p=train.shape
    eye=sp.eye(n,format='csr')
    eq=sp.hstack([train,eye,-eye],format='csr')
    bounds=[(None,None)]*p+[(0,None)]*(2*n)
    cost=np.r_[np.zeros(p),np.ones(2*n)]
    info.update(columns=keys,train=[n,p,train.nnz],test=[*test.shape,test.nnz],
                equality=[*eq.shape,eq.nnz],build_s=time.monotonic()-start)
    save(prefix+'.build.json',info)
    tic=time.monotonic()
    Path(prefix+'.clock').write_text(str(tic))
    result=linprog(cost,A_eq=eq,b_eq=y[tr],bounds=bounds,method='highs')
    elapsed=time.monotonic()-tic
    info.update(fit_s=elapsed,status=result.status,message=result.message,iterations=result.nit,
                peak_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*1024)
    if result.status==0 and elapsed<LIMIT:
        pred=(test@result.x[:p]).astype('<f8')
        assert np.isfinite(pred).all()
        info['prediction']=digest({'prediction':pred})
        pred.tofile(prefix+'.bin')
    info['worker_s']=time.monotonic()-start
    save(prefix+'.json',info)

def supervise():
    import resource
    limit=min(CAP,psutil.virtual_memory().available-1_500_000_000)
    env=dict(os.environ,OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',
             MKL_NUM_THREADS='1',PYTHONHASHSEED='0')
    summary=dict(ceiling_bytes=limit,runs=[],verdict='HOLD')
    for name in ['one','two']:
        assert not list(Path('.').glob(name+'.*'))
        def constrain():
            resource.setrlimit(resource.RLIMIT_AS,(limit,limit))
        proc=subprocess.Popen([sys.executable,__file__,name],env=env,preexec_fn=constrain)
        child=psutil.Process(proc.pid)
        clock=Path(name+'.clock')
        peak=0
        began=None
        reason=None
        while proc.poll() is None:
            try: peak=max(peak,child.memory_info().rss)
            except psutil.NoSuchProcess: break
            if began is None and clock.exists():
                raw=clock.read_text()
                if raw: began=float(raw)
            if peak>=limit or psutil.virtual_memory().available<800_000_000: reason='memory guard'
            if began and time.monotonic()-began>=LIMIT: reason='wall guard'
            if reason: proc.kill(); break
            time.sleep(.2)
        code=proc.wait()
        rec=dict(exit=code,observed_peak=peak,guard=reason)
        summary['runs'].append(rec)
        save('summary.json',summary)
        if code or reason: return
        d=json.loads(Path(name+'.json').read_text())
        if d['status'] or d['fit_s']>=LIMIT or d['peak_bytes']>=limit: return
    a,b=[json.loads(Path(k+'.json').read_text()) for k in ['one','two']]
    same=Path('one.bin').read_bytes()==Path('two.bin').read_bytes()
    checks=all(a[k]==b[k] for k in ('X','Y','pair_order','train','test','columns','prediction'))
    summary.update(identical=same,matching_inputs_and_hashes=checks,
                   projected_fit_hours=1816*(a['fit_s']+b['fit_s'])/7200,
                   verdict='PASS' if same and checks else 'HOLD')
    save('summary.json',summary)

if __name__=='__main__':
    if len(sys.argv)==1: supervise()
    else: worker(sys.argv[1])
