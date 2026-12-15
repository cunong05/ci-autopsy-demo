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
    """Live Nexus Auto provider (model 'auto' on api.fireworks.ai)."""
    name = "nexus"
    API = "https://api.fireworks.ai/inference/v1/chat/completions"

    def __init__(self):
        import os
        self.key = os.environ.get("NEXUS_API_KEY")
        if not self.key and os.path.exists("/root/nexus.env"):
            for line in open("/root/nexus.env"):
                if line.startswith("NEXUS_API_KEY="):
                    self.key = line.strip().split("=", 1)[1]
        if not self.key:
            raise RuntimeError("NEXUS_API_KEY missing (set env or /root/nexus.env)")

    # rough per-token estimate for ultrafast flash-class models (USD per 1M)
    PRICE_IN, PRICE_OUT = 0.15, 1.50

    def triage(self, files, diff, pr):
        import urllib.request
        touched = [f["filename"] for f in files]
        prompt = (
            "You are a PR triage agent. Classify the pull request. "
            'Reply with ONLY a JSON object: {"severity": "critical|major|minor|cosmetic", '
            '"reason": "<one line>", "suggested_reviewer": "<team or user>", '
            '"flaky_or_regression": "flaky|regression|n/a"}.\n'
            "PR title: %s\nFiles touched: %s\nDiff:\n%s" % (pr.get("title"), touched, diff[:6000])
        )
        body = json.dumps({"model": "auto", "max_tokens": 300,
                           "response_format": {"type": "json_object"},
                           "messages": [{"role": "user", "content": prompt}]}).encode()
        req = urllib.request.Request(self.API, data=body, headers={
            "Authorization": "Bearer " + self.key, "Content-Type": "application/json"})
        t0 = time.perf_counter()
        with urllib.request.urlopen(req, timeout=60) as r:
            resp = json.load(r)
        ms = (time.perf_counter() - t0) * 1000
        usage = resp.get("usage", {})
        u = usage.get("prompt_tokens", 0) * self.PRICE_IN / 1e6 + \
            usage.get("completion_tokens", 0) * self.PRICE_OUT / 1e6
        out = resp["choices"][0]["message"].get("content") or ""
        try:
            j = json.loads(out[out.find("{"):out.rfind("}") + 1])
        except Exception:
            j = {"severity": "major", "reason": out[:200] or "unparseable", "suggested_reviewer": "code-owner"}
        return {
            "provider": "nexus-auto",
            "mode": "NEXUS (live)",
            "nexus_note": "Nexus Auto connected — angka latensi/biaya hasil Nexus live",
            "nexus_model": resp.get("model"),
            "severity": j.get("severity", "major"), "reason": j.get("reason", ""),
            "files": touched, "suggested_reviewer": j.get("suggested_reviewer", "code-owner"),
            "latency_ms": round(ms, 2),
            "tokens": {"in": usage.get("prompt_tokens"), "out": usage.get("completion_tokens")},
            "cost_est": round(u, 6), "cost_note": "USD est. @ $0.15/$1.50 per 1M tok (ultrafast flash-class)"}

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
