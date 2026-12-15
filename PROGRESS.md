# CI Autopsy — Progress Tracker

Maintained continuously during the build. See the commit history for the full day-by-day work log.

## Buildathon checklist
- [x] **D1** Vertical slice — repo + demo PR with red CI + Triage card + dashboard
- [x] **D2+D3** 4 new agents (FailureDoctor, DuplicateHunter, ReviewerRouter, BlastRadius) + parallel `--provider all` + 5-card dashboard
- [x] Nexus Auto LIVE (model `auto`, real latency/cost numbers)
- [x] **D4** 8 demo PR scenarios + repo cleanup + dashboard polish
  - 8 scenario PRs (branch `scenario/*`): #2 typo-hotfix (🟢), #3 dup-express (🔴 duplicate of PR #1), #4 rename-module (🟢, blast radius), #5 auth-touch (🟢, sensitive), #6 migration-flag (🟢, sensitive), #7 flaky-test (🔴 flaky by design), #8 build-config-break (🔴 setup-python 3.99), #9 large-multimodule (🟢, major diff)
  - `demo/pr-1` untouched — stays red as the demo artifact
  - Main repaired (PR #1 hidden fee removed) so scenario colors are purely from each change
  - Repo cleaned: duplicate `autopsy/` clone removed from git tracking + `.gitignore`
  - Dashboard polish: repo-style header, severity legend, per-card agent toggle filter, MODE badge — still 1 HTML file
  - GitHub Pages live: https://cunong05.github.io/ci-autopsy-demo/ (real data, 5 cards)
- [x] **D5** 90-second demo video + README "How to run" + X/LinkedIn post draft
- [ ] **SUBMIT**: final submission by the repo owner

## Latest live numbers (PR #1, 5 agents in parallel)
- Wall-clock: ~5–8s | Σ cost est: ~$0.0018 | model: Nexus Auto (ultrafast flash-class)

## Milestone log
- D1 done — vertical slice end-to-end (commit `d1-vertical-slice`)
- Nexus pass redeemed + wired (commit `f704d3c`)
- D2+D3 done — 5 agents running in parallel (commit `20c4a4a`)
- D4 done — 8 scenario PRs, dashboard polish (commits `69a11eb`, `66c79ce`, `054cad6`)
- Repo fully internationalized to English; dashboard served via GitHub Pages (commit `687eaf5`)
