"""SYMBIONT-ACCUMULATION-001-V0 record adapter (read-only).
Indexes the latest version of every .md file across origin/* branches of Sentinel_EAR.
Exclusions: non-markdown files (all data), any path naming the ENG-001-A seal or a holdout,
and this line's own synthesis documents (to avoid self-citation)."""
import subprocess, re, sys
EXCL = re.compile(r"(eng-001|holdout|sealed|/data/|symbiont-synthesis|symbiont-accumulation)", re.I)
def git(*a): return subprocess.run(["git",*a],capture_output=True,text=True).stdout
def index():
    best={}
    for b in git("branch","-r","--format=%(refname:short)").split():
        if b.endswith("HEAD") or b=="origin": continue
        ts,h=git("log","-1","--format=%ct %h",b).split()
        for p in git("ls-tree","-r","--name-only",b).split("\n"):
            if not p.endswith(".md") or EXCL.search(p): continue
            if p not in best or int(ts)>best[p][0]: best[p]=(int(ts),b,h)
    return best
def text(b,p): return git("show",f"{b}:{p}")
def verify(b,p,quote):
    """Provenance only: quote occurs verbatim at that ref. Returns line number or None."""
    for i,l in enumerate(text(b,p).split("\n"),1):
        if quote in l: return i
    return None
if __name__=="__main__":
    idx=index()
    for k in sys.argv[1:]:
        print("##",k)
        for p,(ts,b,h) in sorted(idx.items()):
            if re.search(k,text(b,p),re.I): print(" ",h,b,p)
