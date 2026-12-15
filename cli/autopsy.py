#!/usr/bin/env python3
"""CI Autopsy — 5 parallel triage agents (D2+D3).

Usage:
  python3 cli/autopsy.py --pr <N> [--repo owner/name] [--provider heuristic|nexus|all]

--provider all runs all 5 agents in PARALLEL (ThreadPoolExecutor) on Nexus Auto
and prints one combined card: {cards: [...]}.

Agents:
  Triage          — severity classification (existing)
  FailureDoctor   — failed CI run root cause + suggested patch (proposal only)
  DuplicateHunter — similar closed/open PRs & issues + similarity scores
  ReviewerRouter  — reviewers from file ownership / commits / CODEOWNERS
  BlastRadius     — impacted modules + sensitive areas + risk note
"""
import argparse, base64, json, os, subprocess, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor

DEFAULT_REPO = "cunong05/ci-autopsy-demo"
SENSITIVE = ("payment", "auth", "token", "migration", "secret", "billing", "crypto")

# ---------------------------------------------------------------- GitHub API
def _token():
    t = os.environ.get("GH_TOKEN")
    if t:
        return t
    try:
        return subprocess.check_output(["gh", "auth", "token"], text=True).strip()
    except Exception:
        sys.exit("error: no GitHub token (set GH_TOKEN or run `gh auth login`)")

def gh(path):
    req = urllib.request.Request(
        "https://api.github.com" + path,
        headers={"Authorization": "token " + _token(),
                 "Accept": "application/vnd.github+json",
                 "User-Agent": "ci-autopsy"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)

def gh_raw(path):
    """For log download endpoints that return raw text."""
    req = urllib.request.Request(
        "https://api.github.com" + path,
        headers={"Authorization": "token " + _token(),
                 "Accept": "application/vnd.github+json",
                 "User-Agent": "ci-autopsy"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read().decode("utf-8", "replace")

# ---------------------------------------------------------------- providers
class HeuristicProvider:
    """Rule-based, zero-cost, zero-latency provider (fallback)."""
    name = "heuristic"

    def triage(self, files, diff, pr):
        t0 = time.perf_counter()
        touched = [f["filename"] for f in files]
        hits = sorted({s for f in touched for s in SENSITIVE if s in f.lower()})
        severity = "critical" if hits else ("major" if len(touched) > 3 else "minor")
        reason = ("touches sensitive area: " + ", ".join(hits) if hits
                  else "regular change across %d file(s)" % len(touched))
        suggested = "security-team" if hits else "code-owner"
        ms = (time.perf_counter() - t0) * 1000
        return {
            "agent": "Triage", "provider": "heuristic-local", "mode": "HEURISTIC (local)",
            "severity": severity, "reason": reason, "files": touched,
            "suggested_reviewer": suggested,
            "latency_ms": round(ms, 2), "cost_est": 0.0}

class NexusProvider:
    """Live Nexus Auto provider (model 'auto' on api.fireworks.ai)."""
    name = "nexus"
    API = "https://api.fireworks.ai/inference/v1/chat/completions"
    PRICE_IN, PRICE_OUT = 0.15, 1.50  # USD per 1M tok, ultrafast flash-class est.

    def __init__(self):
        self.key = os.environ.get("NEXUS_API_KEY")
        if not self.key and os.path.exists("/root/nexus.env"):
            for line in open("/root/nexus.env"):
                if line.startswith("NEXUS_API_KEY="):
                    self.key = line.strip().split("=", 1)[1]
        if not self.key:
            raise RuntimeError("NEXUS_API_KEY missing (set env or /root/nexus.env)")

    # ---- generic JSON call ---------------------------------------------
    def ask(self, prompt, max_tokens=400):
        """One Nexus Auto call. Returns (parsed_json, meta)."""
        body = json.dumps({"model": "auto", "max_tokens": max_tokens,
                           "response_format": {"type": "json_object"},
                           "messages": [{"role": "user", "content": prompt}]}).encode()
        req = urllib.request.Request(self.API, data=body, headers={
            "Authorization": "Bearer " + self.key, "Content-Type": "application/json"})
        t0 = time.perf_counter()
        with urllib.request.urlopen(req, timeout=90) as r:
            resp = json.load(r)
        ms = (time.perf_counter() - t0) * 1000
        usage = resp.get("usage", {})
        u = usage.get("prompt_tokens", 0) * self.PRICE_IN / 1e6 + \
            usage.get("completion_tokens", 0) * self.PRICE_OUT / 1e6
        out = resp["choices"][0]["message"].get("content") or ""
        try:
            j = json.loads(out[out.find("{"):out.rfind("}") + 1])
        except Exception:
            j = None
        meta = {"model": resp.get("model"), "latency_ms": round(ms, 2),
                "tokens": {"in": usage.get("prompt_tokens"),
                           "out": usage.get("completion_tokens")},
                "cost_est": round(u, 6), "raw": out}
        return j, meta

    @staticmethod
    def _card(agent, j, meta, fallback_note="unparseable model output"):
        return {
            "agent": agent, "provider": "nexus-auto", "mode": "NEXUS (live)",
            "nexus_model": meta["model"], "latency_ms": meta["latency_ms"],
            "tokens": meta["tokens"], "cost_est": meta["cost_est"],
            "cost_note": "USD est. @ $0.15/$1.50 per 1M tok (rate estimate, not an official invoice)",
            "_raw": meta["raw"][:200] if j is None else None, "_err": fallback_note if j is None else None,
            **(j or {})}

    # ---- agents ---------------------------------------------------------
    def triage(self, files, diff, pr):
        touched = [f["filename"] for f in files]
        prompt = (
            "You are a PR triage agent. Classify the pull request. "
            'Reply with ONLY a JSON object: {"severity": "critical|major|minor|cosmetic", '
            '"reason": "<one line>", "suggested_reviewer": "<team or user>", '
            '"flaky_or_regression": "flaky|regression|n/a"}.\n'
            "PR title: %s\nFiles touched: %s\nDiff:\n%s" % (pr.get("title"), touched, diff[:6000])
        )
        j, meta = self.ask(prompt)
        card = self._card("Triage", j, meta)
        card["files"] = touched
        return card

    def failure_doctor(self, repo, pr, files, diff):
        """Fetch failed CI run logs -> root cause + patch proposal."""
        ctx = {"failed_jobs": [], "log_excerpt": ""}
        try:
            runs = gh("/repos/%s/actions/runs?per_page=10" % repo)
            run = next((r for r in runs.get("workflow_runs", [])
                        if r["head_sha"] == pr["head"]["sha"]), None)
            if run is None and runs.get("workflow_runs"):
                run = runs["workflow_runs"][0]
            if run:
                ctx["run"] = {"id": run["id"], "status": run["status"],
                              "conclusion": run["conclusion"]}
                if run["conclusion"] == "failure":
                    jobs = gh("/repos/%s/actions/runs/%d/jobs" % (repo, run["id"]))
                    for j_ in jobs.get("jobs", []):
                        steps = [{"name": s["name"], "conclusion": s["conclusion"]}
                                 for s in j_.get("steps", []) if s["conclusion"] == "failure"]
                        if steps or j_.get("conclusion") == "failure":
                            ctx["failed_jobs"].append({"name": j_["name"], "failed_steps": steps,
                                                       "id": j_["id"]})
                    if ctx["failed_jobs"]:
                        try:
                            log = gh_raw("/repos/%s/actions/jobs/%d/logs"
                                         % (repo, ctx["failed_jobs"][0]["id"]))
                            ctx["log_excerpt"] = log[-4000:]
                        except Exception as e:
                            ctx["log_excerpt"] = "(log unavailable: %s)" % e
        except Exception as e:
            ctx["fetch_error"] = str(e)
        prompt = (
            "You are FailureDoctor, a CI failure diagnosis agent. "
            'Reply with ONLY a JSON object: {"root_cause": "<one line>", '
            '"flaky_or_regression": "flaky|regression|build-config", '
            '"suggested_patch": "<unified diff text — USULAN saja, jangan auto-apply>"}.\n'
            "PR: #%s %s\nFiles: %s\nDiff:\n%s\nCI context: %s"
            % (pr.get("number"), pr.get("title"),
               [f["filename"] for f in files], diff[:4000], json.dumps(ctx)[:6000])
        )
        j, meta = self.ask(prompt, max_tokens=600)
        return self._card("FailureDoctor", j, meta)

    def duplicate_hunter(self, repo, pr, diff):
        """Search closed+open PRs/issues -> duplicates with similarity scores."""
        candidates = []
        try:
            q = urllib.parse.quote("repo:%s type:pr state:closed" % repo)
            res = gh("/search/issues?q=%s&per_page=10" % q)
            for it in res.get("items", []):
                if it.get("number") == pr.get("number"):
                    continue
                candidates.append({"number": it["number"], "title": it["title"],
                                   "state": "closed"})
            q2 = urllib.parse.quote("repo:%s type:issue state:open" % repo)
            for it in gh("/search/issues?q=%s&per_page=5" % q2).get("items", []):
                candidates.append({"number": it["number"], "title": it["title"],
                                   "state": "open"})
        except Exception as e:
            candidates = [{"error": str(e)}]
        prompt = (
            "You are DuplicateHunter. Compare the current PR against repo history. "
            'Reply with ONLY a JSON object: {"duplicates": [{"number": <int>, '
            '"title": "<str>", "similarity": <0.0-1.0>}], "verdict": "none|possible|likely"}.\n'
            "Current PR #%s: %s\nDiff:\n%s\nCandidate history (closed PRs & open issues): %s"
            % (pr.get("number"), pr.get("title"), diff[:4000], json.dumps(candidates)[:4000])
        )
        j, meta = self.ask(prompt)
        return self._card("DuplicateHunter", j, meta)

    def reviewer_router(self, repo, pr, files):
        """File ownership via commits/CODEOWNERS -> reviewer list."""
        ctx = {}
        try:
            commits = gh("/repos/%s/pulls/%d/commits?per_page=20" % (repo, pr["number"]))
            ctx["commit_authors"] = sorted({c["author"]["login"] for c in commits
                                            if c.get("author") and c["author"].get("login")})
        except Exception:
            ctx["commit_authors"] = []
        owners = ""
        for branch in (pr.get("base", {}).get("ref"), "main"):
            if not branch:
                continue
            try:
                r = gh("/repos/%s/contents/CODEOWNERS?ref=%s" % (repo, branch))
                owners = base64.b64decode(r["content"]).decode("utf-8", "replace")
                break
            except Exception:
                pass
        ctx["codeowners"] = owners[:2000] or "(no CODEOWNERS)"
        prompt = (
            "You are ReviewerRouter. Pick the best reviewers for this PR based on "
            "CODEOWNERS, commit authors, and touched files. "
            'Reply with ONLY a JSON object: {"reviewers": ["<login>", ...], '
            '"based_on": "<one line explaining the choice>"}.\n'
            "PR #%s by %s: %s\nFiles: %s\nContext: %s"
            % (pr.get("number"), pr.get("user", {}).get("login"), pr.get("title"),
               [f["filename"] for f in files], json.dumps(ctx))
        )
        j, meta = self.ask(prompt)
        return self._card("ReviewerRouter", j, meta)

    def blast_radius(self, files, diff):
        touched = [f["filename"] for f in files]
        prompt = (
            "You are BlastRadius, an impact analysis agent. "
            'Reply with ONLY a JSON object: {"impacted_modules": ["<module/path>", ...], '
            '"sensitive_areas": ["payment"|"auth"|"migration"|"none", ...], '
            '"risk_note": "<one line>"}.\n'
            "Files touched: %s\nDiff:\n%s" % (touched, diff[:6000])
        )
        j, meta = self.ask(prompt)
        card = self._card("BlastRadius", j, meta)
        card["files"] = touched
        return card

PROVIDERS = {"heuristic": HeuristicProvider, "nexus": NexusProvider}

# ---------------------------------------------------------------- main
def _enrich(card, repo, pr):
    card["repo"], card["pr"], card["title"] = repo, pr["number"], pr["title"]
    card["author"] = pr["user"]["login"]
    return card

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pr", type=int, required=True)
    ap.add_argument("--repo", default=DEFAULT_REPO)
    ap.add_argument("--provider", default="heuristic", choices=PROVIDERS.keys() | {"all"})
    args = ap.parse_args()

    pr = gh("/repos/%s/pulls/%d" % (args.repo, args.pr))
    files = gh("/repos/%s/pulls/%d/files?per_page=100" % (args.repo, args.pr))
    diff = "\n".join(f.get("patch", "") for f in files)

    cards = []
    t0 = time.perf_counter()
    if args.provider == "heuristic":
        cards.append(_enrich(PROVIDERS["heuristic"]().triage(files, diff, pr), args.repo, pr))
    elif args.provider == "nexus":
        np = NexusProvider()
        cards.append(_enrich(np.triage(files, diff, pr), args.repo, pr))
    else:  # all — 5 agents in parallel on Nexus Auto
        np = NexusProvider()
        jobs = [
            lambda: np.triage(files, diff, pr),
            lambda: np.failure_doctor(args.repo, pr, files, diff),
            lambda: np.duplicate_hunter(args.repo, pr, diff),
            lambda: np.reviewer_router(args.repo, pr, files),
            lambda: np.blast_radius(files, diff),
        ]
        with ThreadPoolExecutor(max_workers=5) as ex:
            for fut in [ex.submit(job) for job in jobs]:
                try:
                    cards.append(_enrich(fut.result(), args.repo, pr))
                except Exception as e:
                    cards.append({"agent": "unknown", "provider": "nexus-auto",
                                  "mode": "NEXUS (live)", "error": str(e),
                                  "latency_ms": 0, "cost_est": 0.0})

    # CI status enrichment (shared)
    ci = "failed"
    try:
        cr = gh("/repos/%s/commits/%s/check-runs" % (args.repo, pr["head"]["sha"]))
        runs = cr.get("check_runs", [])
        ci = runs[0]["conclusion"] if runs else gh("/repos/%s/commits/%s/status" % (args.repo, pr["head"]["sha"]))["state"]
    except Exception:
        pass
    for c in cards:
        c.setdefault("ci_status", ci)

    doc = {"repo": args.repo, "pr": args.pr, "title": pr["title"],
           "author": pr["user"]["login"], "ci_status": ci,
           "wall_clock_ms": round((time.perf_counter() - t0) * 1000, 2),
           "cost_note": "cost_est = rate estimate, not an official invoice",
           "cards": cards}
    if args.provider != "all":
        doc = cards[0]
        doc["total_latency_ms"] = round((time.perf_counter() - t0) * 1000, 2)
    print(json.dumps(doc, indent=2))

if __name__ == "__main__":
    import urllib.parse
    main()
