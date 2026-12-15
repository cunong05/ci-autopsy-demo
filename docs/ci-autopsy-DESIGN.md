# CI Autopsy — Design Doc FINAL (combined agent + user/ChatGPT)

Status: FINAL — approved by user Dec 15. CORRECTION: build starts TODAY without waiting for the Nexus coupon (swappable model adapter; Nexus gets connected when the coupon arrives). D1 vertical slice: Dec 15.
Competition: Fireworks Ultra-fast Buildathon (+ Burn The Chat/OpenUI as a second track)
Track: Indie (solo). Build: Dec 15–21 (submission deadline Dec 21, 14:59 WIB) — do NOT start coding before the Nexus promo code arrives (buildathon rules).
Fallback: Standup-less (/root/fireworks-standupless-DESIGN.md) — fallback decision no later than Dec 18 morning.

## One-liner
One PR or CI failure comes in, five parallel agents on Nexus Auto fill live diagnosis cards within seconds — severity, duplicates, reviewers, test diagnosis + draft patch, blast radius — complete with cost and latency per agent.

## Problem
Maintainers & small teams are overwhelmed triaging PRs/issues/CI failures. Context is scattered across diffs, repo history, CI logs, and file ownership. Existing tools use one big model for every step — slow & expensive for triage that is actually lightweight.

## Solution — parallel triage pipeline
Input: 1 event (PR opened / CI failed). 5 agents at once, narrow tasks, Nexus Auto routing: lightweight steps → ultra-fast open models, hard steps → closed models. Cards fill in streaming as each agent finishes (no waiting for all).

### Five agents (fixed, no additions)
1. **Severity** — critical/major/minor/cosmetic from diff+log + a 1-line reason
2. **Duplicate Hunter** — similar PRs/issues from repo history + similarity scores
3. **Reviewer Router** — from file ownership (blame/CODEOWNERS) + review history
4. **Test Doctor** — CI failure diagnosis, distinguish **flaky vs real regression**, draft patch / missing test
5. **Blast Radius** — impacted files/modules/features + sensitive-area flags (payment, auth, migration)

### Dashboard
- One card per agent, filled via streaming
- Live meters: latency per agent, tokens, cost per route, **total cost vs one frontier model** (numbers as proof)
- Per-card actions: assign reviewer, mark duplicate, apply draft patch, rerun CI
- Burn The Chat variant: the same cards rendered as OpenUI (AI answers = clickable screen)

## Why it wins (judging criteria)
- **Nexus usage**: Auto routing is the core of the product, proven with live numbers
- **Ultra-fast relevance**: massive parallel triage = a natural need for speed; 5 agents finishing together = a feature
- **Originality**: not a generic PR-reviewer; multi-agent cost/latency observability = a rare twist
- **Controlled end-to-end**: our own public demo repo, free GitHub Actions, engineered failures; output = diagnosis (fault-tolerant), not config that must be 100% valid

## Locked scope
- 1 public demo repo (ci-autopsy-demo, cunong05 account) — NO full GitHub App
- GitHub **API polling + PAT** (webhooks only if they turn out to be faster to ship)
- 5 fixed agents; **day-3 fallback: cut to 3 agents** (Severity, Test Doctor, Blast Radius) — 3 good cards > 5 half-finished cards
- Single-page dashboard with no complicated auth; draft patch = proposal, no auto-merge
- **D1 REQUIRES a vertical slice**: 1 PR → 1 agent → 1 card end-to-end before building the rest

## Out of scope
Multi-repo/tenant/billing, auto-merge/auto-close, training/fine-tuning.

## Schedule Dec 15–21 (event-driven)
- **Dec 15**: lock scope, demo repo + example PR & CI failure, pipeline skeleton. **Vertical slice tonight.**
- **Dec 16**: Fireworks demo/office hours → rough end-to-end pipeline + live card dashboard
- **Dec 17**: official rest day (light improvements only)
- **Dec 18**: showcase + submission form opens; polish cost/latency meters; OpenUI card adaptation for Burn The Chat. **Standup-less fallback decision deadline (morning).**
- **Dec 19–20**: repeated demo testing, video in 2 versions (Fireworks + Burn The Chat), README, prepare X/LinkedIn posts (Burn The Chat requires it — post only after build acceptance)
- **Dec 21, 14:59 WIB**: SUBMISSION DEADLINE for both competitions

## 90-second demo script
1. (0–15s) PR opened, CI fails — "how long until the maintainer knows what happened?"
2. (15–45s) Live: dashboard receives the event, 5 cards working in parallel, filling in one by one
3. (45–75s) Zoom into cards: Test Doctor (flaky vs regression + draft patch), Duplicate Hunter finds the same old PR; the meters show cost far below one frontier model
4. (75–90s) Click assign reviewer + apply draft patch; close with "My favorite feature about Fireworks Nexus is…"

## Risks & mitigations
| Risk | Mitigation |
|---|---|
| GitHub integration is painful | 1 demo repo, API polling, no webhook/app |
| Inconsistent agent output | Structured format per agent, validate before display, safe text fallback |
| **Nexus coupon not yet arrived** | **Build the pipeline with a swappable model adapter — start now without Nexus, connect it when the coupon arrives** |
| Code hang/crash (VM lesson) | All batches chunked, load checks, short-lived processes |
| **Same project in 2 competitions** | Check Fireworks & Burn The Chat rules before submitting; if either forbids it → prioritize Fireworks |
| X/LinkedIn posting required (Burn The Chat) | Post copy prepared from day one |
| Hardware prizes shipped to Indonesia | Check shipping & taxes before counting on that category |

## Not yet verified (check soon)
1. Nexus coupon & usage limits (approval email not received yet — check inbox daily)
2. Fireworks × Burn The Chat dual-competition rules
3. $100 OpenUI credit slot (first 150 builds) — still available?
4. Shipping & taxes for Burn The Chat hardware prizes to Indonesia
5. Reusable Standup-less kit: judge Q&A, video structure, X-post template (edit per context)

## Artifacts
- This design doc: /root/ci-autopsy-DESIGN.md (source of truth)
- Fallback: /root/fireworks-standupless-DESIGN.md + /root/standupless-submission-kit.md (reusable non-code sections)
