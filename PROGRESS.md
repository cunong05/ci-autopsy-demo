# CI Autopsy — Progress Tracker (live)

Updated: 15 Des 2026 malam — oleh agent (auto-update setiap milestone)

## Checklist buildathon (deadline submit: 21 Des 14:59 WIB)
- [x] **D1** Vertical slice — repo + PR demo CI merah + Triage card + dashboard ✅ 15 Des
- [x] **D2+D3** 4 agen baru (FailureDoctor, DuplicateHunter, ReviewerRouter, BlastRadius) + paralel `--provider all` + dashboard 5 kartu ✅ 15 Des (maju 2 hari!)
- [x] Nexus Auto LIVE (model `auto`, angka latensi/biaya asli) ✅ 15 Des
- [x] **D4** 8 skenario PR demo + bersih-bersih repo + polish dashboard ✅ 15 Des (maju 1 hari!)
  - 8 PR skenario (branch `scenario/*`): #2 typo-hotfix (🟢), #3 dup-express (🔴 duplikat PR #1), #4 rename-module (🟢, blast radius), #5 auth-touch (🟢, sensitive), #6 migration-flag (🟢, sensitive), #7 flaky-test (🔴 flaky by design), #8 build-config-break (🔴 setup-python 3.99), #9 large-multimodule (🟢, major diff)
  - `demo/pr-1` TIDAK disentuh — tetap merah sebagai artefak demo
  - Main diperbaiki (fee tersembunyi PR #1 dihapus) supaya warna skenario murni dari masing-masing perubahan
  - Repo dibersihkan: folder `autopsy/` (clone ganda) keluar dari git tracking + `.gitignore`
  - Dashboard polish: judul repo-style, legend severity, filter per-kartu (toggle agen), badge MODE tetap — tetap 1 file HTML
- [ ] **D5** (target 17–18 Des): video demo 90 detik + README "How to run" + draft X/LinkedIn post
- [ ] **SUBMIT** (target 18–19 Des): user yang klik submit final

## Angka live terakhir (5 agen paralel, Nexus Auto)
- Wall-clock: ~4.8–5.4 detik | Σ cost est: ~$0.001–0.002 per run | model: Nexus Auto (ultrafast flash-class)
- Contoh output utk video: `demo/scenarios/results/pr3_all.json` (critical, duplikat PR #1), `pr7_all.json` (flaky ~90% gagal by design), `pr9_all.json` (CI hijau, diff besar)

## Log milestone
- 15 Des: D1 done — commit d1-vertical-slice
- 15 Des: Nexus pass redeemed + wired (commit f704d3c)
- 15 Des: D2+D3 done — commit 20c4a4a (5 agen, wall-clock 5.5s)
- 15 Des: D4 done — repo bersih (69a11eb), 8 PR skenario #2–#9 (CI: 5🟢 3🔴), 3 run `--provider all` tersimpan di `demo/scenarios/results/`, dashboard polished
