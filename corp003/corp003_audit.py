"""CORP-003-A founder-local, read-only corporate infrastructure recovery audit.

  py -3.12 corp003_audit.py [--owner skyhacker156] [--work DIR] [--local-mirrors DIR] [--skip-clone]

What it does (read-only on GitHub: it only clones and reads; it never pushes, commits or edits a repository):
  1. inventories the owner's repositories (gh repo list) and ranks those likely to hold corporate records;
  2. mirror-clones each into WORK/mirrors (all branches, tags and reachable history);
  3. scans EVERY blob reachable from any ref (so deleted and older text is covered) and every commit message
     for corporate names, formation, jurisdiction, institutional registrations, banking and IP terms;
     text inside ZIP/DOCX/XLSX entries is searched; PDF text is searched when pypdf is installed;
  4. inventories PDFs, archives and other non-searchable artifacts separately;
  5. deduplicates by content (blob SHA) and records repository, earliest introducing commit and path;
  6. labels each hit heuristically: document-like (possible authoritative record), assertion, or plan.

Outputs in WORK:
  raw/        findings_raw.jsonl, nonsearchable_raw.csv  -> contain context text; KEEP LOCAL, never share
  SANITIZED_SUMMARY.md, sanitized_findings.csv           -> identifiers masked; safe to relay
Python 3.12 standard library; pypdf optional (PDF text). Requires git and (unless --skip-clone) the GitHub CLI.
"""
import argparse
import csv
import io
import json
import os
import re
import subprocess
import sys
import zipfile
from collections import defaultdict
from datetime import date
from pathlib import Path

try:
    import pypdf  # optional
except Exception:  # noqa: BLE001
    pypdf = None

MAX_BLOB = 25 * 1024 * 1024
CUTOFF = None
CONTEXT = 160

TERMS = {
    "entity_name": [r"PDP\s*Group", r"Sentinel\s+Lab(?:s|oratories)", r"Sentinel\s+Labs?\s+LLC"],
    "formation": [r"articles\s+of\s+(?:organization|incorporation|dissolution|amendment)",
                  r"certificate\s+of\s+(?:organization|incorporation|formation|good\s+standing|cancellation)",
                  r"\bincorporat\w*", r"\bformation\b", r"annual\s+report", r"registered\s+agent",
                  r"resident\s+agent", r"secretary\s+of\s+(?:the\s+commonwealth|state)", r"\bbylaws\b",
                  r"operating\s+agreement", r"\bshareholder|\bstock\s+certificate|\bboard\s+of\s+directors"],
    "jurisdiction": [r"\bMassachusetts\b", r"\bDelaware\b", r"\bWyoming\b", r"\bNevada\b", r"\bNew\s+York\b",
                     r"\bSouth\s+Carolina\b", r"\bFlorida\b", r"\bTexas\b", r"\bCalifornia\b", r"\bNew\s+Hampshire\b"],
    "institutional": [r"\bEIN\b", r"employer\s+identification", r"\bCP\s?575\b", r"\bDUNS\b", r"D-U-N-S",
                      r"Dun\s*&\s*Bradstreet", r"\bUEI\b", r"SAM\.gov", r"\bCAGE\b", r"\bBOIR?\b", r"FinCEN",
                      r"\bIRS\b", r"Form\s+(?:1120S?|2553|8832|SS-4)\b", r"\bDOR\b"],
    "banking": [r"\bbank\b", r"\bPayPal\b", r"\bWise\b", r"routing\s+number", r"account\s+(?:number|no\.?)",
                r"\bAmex\b|American\s+Express", r"\bStripe\b", r"\bMercury\b", r"\bRelay\b"],
    "ip": [r"\bpatent\w*", r"\bUSPTO\b", r"provisional\s+application", r"\bassignment\b", r"\btrademark\w*",
           r"\bCIP\b|continuation[- ]in[- ]part", r"\bcopyright\b", r"\blicen[cs]e\s+agreement"],
}
COMPILED = {c: [re.compile(p, re.I) for p in ps] for c, ps in TERMS.items()}
ENTITY = COMPILED["entity_name"]
PRIORITY_WORDS = ("sentinel", "llc", "corp", "legal", "pdp", "governance", "continuum", "ip", "patent", "labs",
                  "company", "business", "admin", "finance", "ear", "research")
DOC_NAME = re.compile(r"(certificate|articles|cp-?575|ein|filing|incorporat|formation|annual[_ -]?report|"
                      r"assignment|patent|uspto|bylaws|operating[_ -]agreement|good[_ -]standing)", re.I)
PLAN_WORDS = re.compile(r"\b(plan(?:ned|s)?|propos\w*|draft|will\s+(?:be|file|transfer)|intend\w*|todo|to\s+do|"
                        r"should|recommend\w*|next\s+step)\b", re.I)

# Masking for sanitized outputs: identifiers, credentials, account-like numbers.
MASKS = [
    (re.compile(r"\b\d{2}-\d{7}\b"), "[EIN-like]"),
    (re.compile(r"\b\d{3}-\d{2}-\d{4}\b"), "[SSN-like]"),
    (re.compile(r"\b(?:AKIA|ASIA)[A-Z0-9]{12,}\b"), "[KEY]"),
    (re.compile(r"\b(?:sk|pk|rk|PK|AK)[-_A-Za-z0-9]{16,}\b"), "[KEY]"),
    (re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b"), "[TOKEN]"),
    (re.compile(r"(?i)\b(pin|cid|password|passwd|secret|token|api[_ -]?key)\b\s*[:=#]?\s*\S+"), r"\1 [MASKED]"),
    (re.compile(r"\b\d{6,}\b"), "[NUMBER]"),
    (re.compile(r"\b[A-Z0-9]{12}\b(?=.*\bUEI\b)", re.I), "[UEI-like]"),
]


def sanitize(s):
    for rx, rep in MASKS:
        s = rx.sub(rep, s)
    return s


def run(cmd, cwd=None, check=True):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True)
    if check and r.returncode != 0:
        raise RuntimeError("%s failed: %s" % (" ".join(cmd[:3]), r.stderr.decode("utf-8", "replace")[:400]))
    return r.stdout


# --- 1. inventory and clone ------------------------------------------------------------------------------
def inventory(owner):
    out = run(["gh", "repo", "list", owner, "--limit", "1000", "--json",
               "name,isPrivate,isFork,isArchived,pushedAt,description,diskUsage"])
    repos = json.loads(out)
    for r in repos:
        text = (r["name"] + " " + (r.get("description") or "")).lower()
        r["priority"] = sum(w in text for w in PRIORITY_WORDS)
    return sorted(repos, key=lambda r: (-r["priority"], r["name"].lower()))


def mirror(owner, name, mdir, refresh=False):
    dest = mdir / (name + ".git")
    if dest.exists():
        if refresh:
            run(["git", "remote", "update", "--prune"], cwd=dest, check=False)
    else:
        run(["git", "clone", "--mirror", "--quiet", "https://github.com/%s/%s.git" % (owner, name), str(dest)])
    return dest


# --- 2-3. scan ------------------------------------------------------------------------------------------
def kind_of(data, path):
    p = path.lower()
    if data[:5] == b"%PDF-":
        return "pdf"
    if data[:4] == b"PK\x03\x04":
        return "zip"
    if b"\x00" in data[:8000]:
        return "binary"
    if p.endswith((".png", ".jpg", ".jpeg", ".gif", ".tif", ".tiff", ".heic")):
        return "binary"
    return "text"


def pdf_text(data):
    if pypdf is None:
        return None
    try:
        rd = pypdf.PdfReader(io.BytesIO(data))
        return "\n".join((pg.extract_text() or "") for pg in rd.pages[:200])
    except Exception:  # noqa: BLE001
        return None


def hits_in(text):
    out = []
    for cat, rxs in COMPILED.items():
        for rx in rxs:
            for m in rx.finditer(text):
                a, b = max(0, m.start() - CONTEXT), min(len(text), m.end() + CONTEXT)
                out.append((cat, m.group(0), text[a:b].replace("\n", " ").replace("\r", " ")))
                if len(out) > 400:
                    return out
    return out


def relevant(hits):
    """Keep a blob only if it names an entity, or has >= 2 categories of corporate terms (reduces noise)."""
    cats = {h[0] for h in hits}
    return "entity_name" in cats or len(cats - {"jurisdiction"}) >= 2


def all_blobs(repo, before=None):
    cmd = ["git", "rev-list", "--all", "--objects"] + (["--before=" + before] if before else [])
    out = run(cmd, cwd=repo, check=False).decode("utf-8", "replace")
    paths = {}
    for line in out.splitlines():
        parts = line.split(" ", 1)
        if len(parts) == 2:
            paths.setdefault(parts[0], parts[1])
    return paths


def cat_batch(repo, shas):
    """Yield (sha, type, data) for each object via one git cat-file --batch process."""
    p = subprocess.Popen(["git", "cat-file", "--batch"], cwd=repo, stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    for sha in shas:
        p.stdin.write((sha + "\n").encode())
        p.stdin.flush()
        header = p.stdout.readline().decode().split()
        if len(header) < 3:
            continue
        typ, size = header[1], int(header[2])
        data = p.stdout.read(size)
        p.stdout.read(1)
        yield sha, typ, data
    p.stdin.close()
    p.wait()


def path_first_added(repo, before=None):
    """One pass: path -> (earliest commit that added it, date). Approximate provenance (fast)."""
    cmd = ["git", "log", "--all", "--reverse", "--format=C|%H|%ad", "--date=short", "--name-only",
           "--diff-filter=A"] + (["--before=" + before] if before else [])
    out = run(cmd, cwd=repo, check=False).decode("utf-8", "replace").splitlines()
    first, cur = {}, None
    for line in out:
        if line.startswith("C|"):
            _, c, d = (line.split("|") + ["", ""])[:3]
            cur = (c, d)
        elif line.strip() and cur and line not in first:
            first[line] = cur
    return first


def introducing_commit(repo, sha):
    out = run(["git", "log", "--all", "--reverse", "--format=%H|%ad|%D", "--date=short", "--find-object=" + sha],
              cwd=repo, check=False).decode("utf-8", "replace").splitlines()
    if not out:
        return {"commit": None, "date": None}
    c, d, _ = (out[0].split("|") + ["", ""])[:3]
    refs = run(["git", "branch", "--contains", c, "--format=%(refname:short)"], cwd=repo, check=False)
    rlist = refs.decode("utf-8", "replace").split()
    return {"commit": c, "date": d, "on_refs": rlist[:8], "ref_count": len(rlist)}


def label(path, kind, text_hits_ctx):
    if kind in ("pdf", "zip") or DOC_NAME.search(path or ""):
        return "document_like"
    if any(PLAN_WORDS.search(ctx) for _, _, ctx in text_hits_ctx):
        return "plan_or_proposal"
    return "assertion_or_mention"


def scan_repo(name, repo, raw_f, nonsearch, seen, before=None, exact=False):
    paths = all_blobs(repo, before)
    added = None if exact else path_first_added(repo, before)
    found = 0
    for sha, typ, data in cat_batch(repo, list(paths)):
        if typ != "blob":
            continue
        path = paths[sha]
        if len(data) > MAX_BLOB:
            nonsearch.append([name, sha, path, "too_large", len(data)])
            continue
        kind = kind_of(data, path)
        texts = []
        if kind == "text":
            texts.append(("", data.decode("utf-8", "replace")))
        elif kind == "pdf":
            t = pdf_text(data)
            nonsearch.append([name, sha, path, "pdf_text_searched" if t else "pdf_not_searched", len(data)])
            if t:
                texts.append(("", t))
        elif kind == "zip":
            try:
                zf = zipfile.ZipFile(io.BytesIO(data))
                nonsearch.append([name, sha, path, "zip_archive(%d entries)" % len(zf.namelist()), len(data)])
                for zi in zf.infolist()[:2000]:
                    if zi.file_size > MAX_BLOB:
                        continue
                    b = zf.read(zi)
                    k = kind_of(b, zi.filename)
                    if k == "text" or zi.filename.lower().endswith(".xml"):
                        texts.append((zi.filename, re.sub(r"<[^>]+>", " ", b.decode("utf-8", "replace"))))
                    elif k == "pdf":
                        t = pdf_text(b)
                        nonsearch.append([name, sha, path + "::" + zi.filename,
                                          "pdf_in_zip_searched" if t else "pdf_in_zip_not_searched", zi.file_size])
                        if t:
                            texts.append((zi.filename, t))
                    else:
                        nonsearch.append([name, sha, path + "::" + zi.filename, "binary_in_zip", zi.file_size])
            except Exception:  # noqa: BLE001
                nonsearch.append([name, sha, path, "zip_unreadable", len(data)])
        else:
            if DOC_NAME.search(path) or any(rx.search(path) for rx in ENTITY):
                nonsearch.append([name, sha, path, "binary_document_by_name", len(data)])
            continue
        hits = []
        for inner, t in texts:
            hits += [(c, m, ctx, inner) for c, m, ctx in hits_in(t)]
        if not hits or not relevant([(h[0],) for h in hits]):
            continue
        key = sha
        if key in seen:
            seen[key]["also_in"].append({"repo": name, "path": path})
            continue
        if exact:
            prov = introducing_commit(repo, sha)
        else:
            c, d = added.get(path, (None, None))
            prov = {"commit": c, "date": d, "provenance": "path_first_added (approximate)"}
        rec = {"repo": name, "blob": sha, "path": path, "kind": kind, **prov,
               "label": label(path, kind, [(h[0], h[1], h[2]) for h in hits]),
               "categories": sorted({h[0] for h in hits}), "terms": sorted({h[1].lower() for h in hits})[:40],
               "hits": [{"category": c, "match": m, "inner": i, "context": ctx} for c, m, ctx, i in hits[:60]],
               "also_in": []}
        seen[key] = rec
        found += 1
    for line in run(["git", "log", "--all", "--format=%H|%ad|%s", "--date=short"]
                    + (["--before=" + before] if before else []), cwd=repo,
                    check=False).decode("utf-8", "replace").splitlines():
        c, d, s = (line.split("|", 2) + ["", ""])[:3]
        h = hits_in(s)
        if h and relevant(h):
            key = "commitmsg:" + c
            if key not in seen:
                seen[key] = {"repo": name, "blob": None, "path": "(commit message)", "kind": "commit_message",
                             "commit": c, "date": d, "label": label("", "text", h),
                             "categories": sorted({x[0] for x in h}), "terms": sorted({x[1].lower() for x in h}),
                             "hits": [{"category": a, "match": b, "inner": "", "context": cc} for a, b, cc in h],
                             "also_in": []}
                found += 1
    return found


# --- 5-6. reports ----------------------------------------------------------------------------------------
def pdp_jurisdiction(seen):
    """Jurisdiction words appearing within the same context window as 'PDP Group' (sanitized counts)."""
    counts = defaultdict(set)
    for k, r in seen.items():
        for h in r["hits"]:
            if re.search(r"PDP\s*Group", h["context"], re.I):
                for rx in COMPILED["jurisdiction"]:
                    m = rx.search(h["context"])
                    if m:
                        counts[" ".join(m.group(0).split()).title()].add(
                            (r["repo"], (r.get("commit") or "")[:10], r["path"], r["label"]))
    return {j: sorted(v) for j, v in counts.items()}


def write_reports(work, owner, repos, seen, nonsearch, errors):
    raw = work / "raw"
    raw.mkdir(exist_ok=True)
    with open(raw / "findings_raw.jsonl", "w", encoding="utf-8") as f:
        for r in seen.values():
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    with open(raw / "nonsearchable_raw.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["repo", "blob", "path", "status", "bytes"])
        w.writerows(nonsearch)
    with open(work / "sanitized_findings.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["repo", "path", "kind", "label", "categories", "terms", "introducing_commit", "date",
                    "ref_count", "duplicate_copies", "sample_context_masked"])
        for r in sorted(seen.values(), key=lambda r: (r["label"] != "document_like", r["repo"], r["path"])):
            ctx = next((h["context"] for h in r["hits"] if h["category"] == "entity_name"), r["hits"][0]["context"])
            w.writerow([r["repo"], sanitize(r["path"]), r["kind"], r["label"], ";".join(r["categories"]),
                        ";".join(sanitize(t) for t in r["terms"][:15]), (r.get("commit") or "")[:10],
                        r.get("date") or "", r.get("ref_count", ""), len(r["also_in"]), sanitize(ctx)[:240]])
    lab = defaultdict(int)
    cat = defaultdict(int)
    for r in seen.values():
        lab[r["label"]] += 1
        for c in r["categories"]:
            cat[c] += 1
    ns = defaultdict(int)
    for row in nonsearch:
        ns[row[3].split("(")[0]] += 1
    juris = pdp_jurisdiction(seen)
    L = ["# CORP-003-A sanitized summary (%s)" % date.today().isoformat(), "",
         "History cutoff: %s." % (CUTOFF or "none (all history)"),
         "Owner: %s. Read-only scan of all branches, tags and reachable history. Identifiers masked." % owner,
         "Raw files in raw/ contain unmasked context: keep them local.", "",
         "## Repositories (%d)" % len(repos), "", "| repo | priority | private | fork | pushed | findings |",
         "|---|---|---|---|---|---|"]
    per = defaultdict(int)
    for r in seen.values():
        per[r["repo"]] += 1
    for r in repos:
        L.append("| %s | %s | %s | %s | %s | %d |" % (r["name"], r.get("priority", ""), r.get("isPrivate", ""),
                                                     r.get("isFork", ""), (r.get("pushedAt") or "")[:10],
                                                     per[r["name"]]))
    L += ["", "## Findings (deduplicated by content): %d" % len(seen), "",
          "- by label (heuristic): %s" % dict(lab), "- by category: %s" % dict(cat), "",
          "## PDP Group: jurisdictions named near the entity name", ""]
    if juris:
        for j, rows in sorted(juris.items(), key=lambda x: -len(x[1])):
            docs = sum(1 for x in rows if x[3] == "document_like")
            L.append("- **%s**: %d files (%d document-like)" % (j, len(rows), docs))
            for repo, c, p, lb in rows[:8]:
                L.append("  - %s @ %s : %s (%s)" % (repo, c, sanitize(p), lb))
    else:
        L.append("- No jurisdiction named near 'PDP Group' in any searchable text.")
    L += ["", "## Document-like files (candidates for authoritative records; verify against originals)", ""]
    for r in sorted((r for r in seen.values() if r["label"] == "document_like"), key=lambda r: (r["repo"], r["path"])):
        L.append("- %s : %s (%s, introduced %s @ %s, %d duplicate copies)" % (
            r["repo"], sanitize(r["path"]), r["kind"], r.get("date"), (r.get("commit") or "")[:10], len(r["also_in"])))
    L += ["", "## Non-searchable or partly searchable artifacts", "", "- %s" % dict(ns),
          "- pypdf installed: %s" % (pypdf is not None), ""]
    if errors:
        L += ["## Errors", ""] + ["- %s: %s" % e for e in errors] + [""]
    L += ["Labels are heuristic: 'document_like' means a PDF/archive or a filing-like file name, not a verified "
          "original. Authoritative status must be confirmed against state, IRS or USPTO records.", ""]
    (work / "SANITIZED_SUMMARY.md").write_text("\n".join(L), encoding="utf-8")


def main(argv=None):
    ap = argparse.ArgumentParser(description="CORP-003-A read-only corporate records audit")
    ap.add_argument("--owner", default="skyhacker156")
    ap.add_argument("--work", default=str(Path.home() / "SentinelRuns" / ("CORP003_" + date.today().strftime("%Y%m%d"))))
    ap.add_argument("--local-mirrors", default=None, help="scan existing bare mirrors in this folder (no network)")
    ap.add_argument("--skip-clone", action="store_true", help="never clone; use only existing mirrors")
    ap.add_argument("--mirrors", default=None, help="mirror folder to reuse (default WORK\\mirrors)")
    ap.add_argument("--before", default=None, help="only history before this date, e.g. 2026-11-01")
    ap.add_argument("--refresh", action="store_true", help="fetch updates into existing mirrors")
    ap.add_argument("--exact-provenance", action="store_true", help="slow per-file history search")
    ap.add_argument("--rescan", action="store_true", help="ignore saved per-repo results and scan again")
    a = ap.parse_args(argv)
    work = Path(a.work)
    work.mkdir(parents=True, exist_ok=True)
    (work / "raw" / "partial").mkdir(parents=True, exist_ok=True)
    errors = []
    if a.local_mirrors:
        mdir = Path(a.local_mirrors)
        repos = [{"name": p.name[:-4], "priority": "", "isPrivate": "", "isFork": "", "pushedAt": ""}
                 for p in sorted(mdir.glob("*.git"))]
    else:
        mdir = Path(a.mirrors) if a.mirrors else work / "mirrors"
        mdir.mkdir(parents=True, exist_ok=True)
        inv = work / "raw" / "repo_inventory.json"
        if inv.exists() and not a.refresh:
            repos = json.loads(inv.read_text(encoding="utf-8"))
        else:
            repos = inventory(a.owner)
            inv.write_text(json.dumps(repos, indent=1), encoding="utf-8")
    print("cutoff: %s   mirrors: %s" % (a.before or "none (all history)", mdir), flush=True)
    seen, nonsearch = {}, []
    part = work / "raw" / "partial"
    for i, r in enumerate(repos, 1):
        name = r["name"]
        done = part / (name + ".done")
        if done.exists() and not a.rescan:
            for line in (part / (name + ".jsonl")).read_text(encoding="utf-8").splitlines():
                rec = json.loads(line)
                k = rec["blob"] or ("commitmsg:" + rec["commit"])
                if k in seen:
                    seen[k]["also_in"].append({"repo": name, "path": rec["path"]})
                else:
                    seen[k] = rec
            with open(part / (name + ".ns.csv"), newline="", encoding="utf-8") as f:
                nonsearch += [row[:4] + [int(row[4])] for row in csv.reader(f)]
            print("[%d/%d] %s  (saved results reused)" % (i, len(repos), name), flush=True)
            continue
        print("[%d/%d] %s" % (i, len(repos), name), flush=True)
        try:
            if a.local_mirrors or a.skip_clone:
                repo = mdir / (name + ".git")
                if not repo.exists():
                    raise RuntimeError("no mirror (skipped)")
            else:
                repo = mirror(a.owner, name, mdir, a.refresh)
            before_keys, ns0 = set(seen), len(nonsearch)
            n = scan_repo(name, repo, None, nonsearch, seen, a.before, a.exact_provenance)
            with open(part / (name + ".jsonl"), "w", encoding="utf-8") as f:
                for k, rec in seen.items():
                    if k not in before_keys:
                        f.write(json.dumps(rec, ensure_ascii=False) + "\n")
            with open(part / (name + ".ns.csv"), "w", newline="", encoding="utf-8") as f:
                csv.writer(f).writerows(nonsearch[ns0:])
            done.write_text("ok", encoding="utf-8")
            print("    findings:", n, flush=True)
        except Exception as e:  # noqa: BLE001
            errors.append((name, str(e)[:200]))
            print("    ERROR:", str(e)[:200], flush=True)
    global CUTOFF
    CUTOFF = a.before
    write_reports(work, a.owner, repos, seen, nonsearch, errors)
    print("Done. Share only:", work / "SANITIZED_SUMMARY.md", "and", work / "sanitized_findings.csv")
    print("Keep local:", work / "raw")
    return 0


if __name__ == "__main__":
    sys.exit(main())
