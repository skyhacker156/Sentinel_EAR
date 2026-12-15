"""EFF-B1 one dedicated synthetic world, V0 unchanged generator below."""
import os, sys, time, json, hashlib, subprocess, platform
from pathlib import Path
import psutil

SEED = 233083128050318761514535500396899705184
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
    np.savez('labels.npz',train=y[tr],test=y[~tr])
    info['models']={}
    for model in ('M3','M4','M4x'):
        dfBA=8 if model=='M4x' else 4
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
        for name,df in [('R',5),('B',dfBA),('A',dfBA),('D',4),('C1',4),('H',4)]:
            if name=='H' and model=='M3': continue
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
        for i in ((1,2,3) if model=='M4x' else ()): add('I'+str(i),x['B']*(x['hour']//6==i))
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
        for suffix,m in [('train',train),('test',test)]:
            sp.save_npz(model+suffix+'.npz',m,compressed=False)
        info['models'][model]=dict(train=[n,p,train.nnz],test=[*test.shape,test.nnz],
            columns=keys,knots=info.pop('knots'),csr=hashlib.sha256(b''.join(
            z.tobytes() for mat in (train,test) for z in (mat.indptr,mat.indices,mat.data))).hexdigest())
    info['build_s']=time.monotonic()-start
    save('world.json',info)

def fit(tag):
    import numpy as np, resource
    from scipy import sparse as sp
    from scipy.optimize import linprog
    model=tag[2:]
    X,T=[sp.load_npz(model+s+'.npz') for s in ('train','test')]
    n,p=X.shape
    data=np.load('labels.npz')
    y=data['train'].astype(float)
    dual=tag[0] in 'BC'
    method=dict(A='highs',B='highs-ds',C='highs-ipm',D='highs-ipm')[tag[0]]
    if dual:
        c,eq,rhs,bounds=-y,X.T.tocsr(),np.zeros(p),(-1,1)
    else:
        I=sp.eye(n,format='csr')
        eq=sp.hstack([X,I,-I],format='csr')
        c,rhs,bounds=np.r_[np.zeros(p),np.ones(2*n)],y,[(None,None)]*p+[(0,None)]*(2*n)
    start=time.monotonic()
    r=linprog(c,A_eq=eq,b_eq=rhs,bounds=bounds,method=method)
    row=dict(tag=tag,seconds=time.monotonic()-start,status=r.status,message=r.message,
             nit=r.nit,crossover=r.crossover_nit,p=p,lp=[*eq.shape,eq.nnz])
    if r.success:
        beta,d=(-r.eqlin.marginals,r.x) if dual else (r.x[:p],r.eqlin.marginals)
        err=np.abs(y-X@beta)
        zero=err<=1e-7
        pred=(T@beta).astype('<f8')
        assert np.isfinite(pred).all()
        pred.tofile(tag+'.bin')
        row.update(objective=float(err.sum()),lp_objective=float(-r.fun if dual else r.fun),
            zero=int(zero.sum()),inner=int((zero & (np.abs(d)<1-1e-9)).sum()),
            mae=float(np.abs(data['test']-pred).mean()),sha256=hashlib.sha256(pred.tobytes()).hexdigest())
    row['rss']=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*1024
    save(tag+'.json',row)

def run():
    import resource
    start=time.monotonic()
    env=dict(os.environ,OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',
             MKL_NUM_THREADS='1',PYTHONHASHSEED='0')
    Path('run').mkdir()
    os.chdir('run')
    log=[]
    for tag in ['world']+[a+m for a in ('A1','B1','B2','C1','C2','D1') for m in ('M4x','M3','M4')]:
        tic=time.monotonic()
        cap=min(CAP,psutil.virtual_memory().available-1_500_000_000)
        def guard():
            resource.setrlimit(resource.RLIMIT_AS,(cap,cap))
        proc=subprocess.Popen([sys.executable,os.path.abspath(__file__),tag],env=env,preexec_fn=guard)
        child=psutil.Process(proc.pid)
        peak=0
        why=None
        while proc.poll() is None:
            try: peak=max(peak,child.memory_info().rss)
            except psutil.NoSuchProcess: break
            if time.monotonic()-tic>=LIMIT: why='fit wall'
            if time.monotonic()-start>=10800: why='aggregate wall'
            if peak>=cap or psutil.virtual_memory().available<800000000: why='memory'
            if why: proc.kill(); break
            time.sleep(.1)
        rc=proc.wait()
        elapsed=time.monotonic()-start
        record=dict(tag=tag,exit=rc,peak=peak,cap=cap,wall=time.monotonic()-tic,elapsed=elapsed,guard=why)
        log.append(record)
        save('ledger.json',log)
        print(record,flush=True)
        if rc or why or elapsed>=10800 or record['wall']>=LIMIT: sys.exit('HOLD')
        row=json.loads(Path(tag+'.json').read_text())
        if row.get('rss',0)>=cap: sys.exit('HOLD')

if __name__=='__main__':
    if len(sys.argv)==1: run()
    elif sys.argv[1]=='world': worker('world')
    else: fit(sys.argv[1])
