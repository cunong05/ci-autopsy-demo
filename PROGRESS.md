# CI Autopsy — Progress Tracker (live)

Updated: Dec 15, 2026 (evening) — maintained by the build agent, auto-updated at every milestone.

## Buildathon checklist (submission deadline: Dec 21, 2:59 PM WIB)
- [x] **D1** Vertical slice — repo + demo PR with red CI + Triage card + dashboard ✅ Dec 15
- [x] **D2+D3** 4 new agents (FailureDoctor, DuplicateHunter, ReviewerRouter, BlastRadius) + parallel `--provider all` + 5-card dashboard ✅ Dec 15 (2 days ahead!)
- [x] Nexus Auto LIVE (model `auto`, real latency/cost numbers) ✅ Dec 15
- [x] **D4** 8 demo PR scenarios + repo cleanup + dashboard polish ✅ Dec 15 (1 day ahead!)
  - 8 scenario PRs (branch `scenario/*`): #2 typo-hotfix (🟢), #3 dup-express (🔴 duplicate of PR #1), #4 rename-module (🟢, blast radius), #5 auth-touch (🟢, sensitive), #6 migration-flag (🟢, sensitive), #7 flaky-test (🔴 flaky by design), #8 build-config-break (🔴 setup-python 3.99), #9 large-multimodule (🟢, major diff)
  - `demo/pr-1` untouched — stays red as the demo artifact
  - Main repaired (PR #1 hidden fee removed) so scenario colors are purely from each change
  - Repo cleaned: duplicate `autopsy/` clone removed from git tracking + `.gitignore`
  - Dashboard polish: repo-style header, severity legend, per-card agent toggle filter, MODE badge — still 1 HTML file
  - GitHub Pages live: https://cunong05.github.io/ci-autopsy-demo/ (real data, 5 cards, wall-clock 5.4s)
- [ ] **D5** (target Dec 16): 90-second demo video + README "How to run" + X/LinkedIn post draft
- [ ] **SUBMIT** (target Dec 18–19): final submission by the owner

## Latest live numbers (PR #1, 5 agents in parallel)
- Wall-clock: ~5–8s | Σ cost est: ~$0.0018 | model: Nexus Auto (ultrafast flash-class)

## Milestone log
- Dec 15: D1 done — commit `d1-vertical-slice`
- Dec 15: Nexus pass redeemed + wired (commit `f704d3c`)
- Dec 15: D2+D3 done — commit `20c4a4a` (5 agents, wall-clock 5.5s)
- Dec 15: D4 done — commits `69a11eb`, `66c79ce`, `054cad6` (8 scenario PRs, dashboard polish)
- Dec 15: GitHub Pages enabled — dashboard publicly reachable
