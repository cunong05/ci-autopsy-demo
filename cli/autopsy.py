#!/usr/bin/env python3
"""CI Autopsy — Triage card generator (D1 vertical slice).

Usage: python3 cli/autopsy.py --pr <N> [--repo owner/name] [--provider heuristic|nexus]

Fetches PR diff + failed CI logs from the GitHub API (auth via `gh auth token`
or GH_TOKEN), runs a swappable model provider, and prints a Triage card JSON:
  {severity, reason, files, suggested_reviewer, latency_ms, cost_est}
"""
import argparse, base64, json, os, subprocess, sys, time, urllib.request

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

# ---------------------------------------------------------------- providers
class HeuristicProvider:
    """Rule-based, zero-cost, zero-latency provider (default for D1)."""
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
        card = {
            "provider": "heuristic-local",
            "mode": "HEURISTIC (local)",
            "nexus_note": "Nexus: not connected — latensi/biaya adalah estimasi lokal, BUKAN hasil Nexus",
            "severity": severity, "reason": reason, "files": touched,
            "suggested_reviewer": suggested,
            "latency_ms": round(ms, 2), "cost_est": 0.0}
        return card

class NexusProvider:
    """Stub for the Nexus Auto provider — wired when the coupon arrives."""
    name = "nexus"

    def __init__(self):
        raise NotImplementedError(
            "Nexus provider not yet connected (waiting for coupon). "
            "Use --provider heuristic.")

PROVIDERS = {"heuristic": HeuristicProvider, "nexus": NexusProvider}

# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pr", type=int, required=True)
    ap.add_argument("--repo", default=DEFAULT_REPO)
    ap.add_argument("--provider", default="heuristic", choices=PROVIDERS)
    args = ap.parse_args()

    t0 = time.perf_counter()
    pr = gh("/repos/%s/pulls/%d" % (args.repo, args.pr))
    files = gh("/repos/%s/pulls/%d/files?per_page=100" % (args.repo, args.pr))
    diff = "\n".join(f.get("patch", "") for f in files)

    card = PROVIDERS[args.provider]().triage(files, diff, pr)
    card["repo"] = args.repo
    card["pr"] = args.pr
    card["title"] = pr["title"]
    card["author"] = pr["user"]["login"]
    card["ci_status"] = "failed"  # enriched by check/status polling below
    try:
        st = gh("/repos/%s/commits/%s/status" % (args.repo, pr["head"]["sha"]))
        card["ci_status"] = st["state"]
    except Exception:
        pass
    card["total_latency_ms"] = round((time.perf_counter() - t0) * 1000, 2)
    print(json.dumps(card, indent=2))

if __name__ == "__main__":
    main()
