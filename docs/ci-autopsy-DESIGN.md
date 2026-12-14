# CI Autopsy — Design Doc FINAL (gabungan agent + user/ChatGPT)

Status: FINAL — disetujui user 15 Des. KOREKSI: build mulai HARI INI tanpa menunggu kupon Nexus (adapter model swappable; Nexus disambungkan saat kupon tiba). D1 vertical slice: 15 Des.
Kompetisi: Fireworks Ultra-fast Buildathon (+ Burn The Chat/OpenUI sebagai jalur kedua)
Track: Indie (solo). Build: 15–21 Des (deadline submit 21 Des 14:59 WIB) — JANGAN mulai koding sebelum promo code Nexus masuk (rules buildathon).
Cadangan: Standup-less (/root/fireworks-standupless-DESIGN.md) — keputusan pindah cadangan paling lambat 18 Des pagi.

## Satu kalimat
Satu PR atau kegagalan CI masuk, lima agen paralel di Nexus Auto mengisi kartu diagnosis live dalam hitungan detik — severity, duplikat, reviewer, diagnosis tes + draft patch, blast radius — lengkap dengan biaya dan latensi per agen.

## Problem
Maintainer & tim kecil kewalahan memilah PR/issue/CI failure. Konteks tersebar di diff, history repo, log CI, kepemilikan file. Alat existing pakai satu model besar untuk semua langkah — lambat & mahal untuk triase yang sebenarnya ringan.

## Solusi — pipeline triase paralel
Input: 1 event (PR dibuka / CI gagal). 5 agen bersamaan, tugas sempit, routing Nexus Auto: langkah ringan → open model ultra-fast, langkah sulit → closed model. Kartu terisi streaming saat tiap agen selesai (bukan menunggu semua).

### Lima agen (tetap, tidak ditambah)
1. **Severity** — critical/major/minor/cosmetic dari diff+log + alasan 1 baris
2. **Duplicate Hunter** — PR/issue serupa dari history repo + skor kemiripan
3. **Reviewer Router** — dari kepemilikan file (blame/CODEOWNERS) + history review
4. **Test Doctor** — diagnosis kegagalan CI, bedakan **flaky vs regresi asli**, draft patch / tes hilang
5. **Blast Radius** — file/modul/fitur terdampak + tanda area sensitif (payment, auth, migrasi)

### Dashboard
- Kartu per agen, streaming terisi
- Meter live: latensi per agen, token, biaya per route, **total biaya vs satu model frontier** (bukti angka)
- Aksi per kartu: assign reviewer, tandai duplikat, terapkan draft patch, rerun CI
- Burn The Chat variant: kartu sama dirender sebagai OpenUI (jawaban AI = layar bisa diklik)

## Kenapa menang (kriteria juri)
- **Nexus usage**: routing Auto adalah inti produk, dibuktikan angka live
- **Ultra-fast relevance**: triase paralel massal = kebutuhan natural kecepatan; 5 agen selesai bersamaan = fitur
- **Originality**: bukan PR-reviewer generik; observability biaya/latensi multi-agen = twist jarang
- **End-to-end terkendali**: repo demo publik sendiri, GitHub Actions gratis, failure direkayasa; output = diagnosis (toleran kesalahan), bukan config yang harus valid 100%

## Scope yang dikunci
- 1 repo demo publik (ci-autopsy-demo, akun cunong05) — TANPA GitHub App penuh
- GitHub **API polling + PAT** (webhook hanya kalau ternyata lebih cepat jalan)
- 5 agen tetap; **fallback hari ke-3: potong ke 3 agen** (Severity, Test Doctor, Blast Radius) — 3 kartu bagus > 5 kartu setengah jadi
- Dashboard 1 halaman tanpa auth rumit; draft patch = usulan, tidak auto-merge
- **D1 WAJIB vertical slice**: 1 PR → 1 agen → 1 kartu end-to-end sebelum bangun sisanya

## Di luar scope
Multi-repo/tenant/billing, auto-merge/auto-close, training/fine-tuning.

## Jadwal 15–21 Des (event-driven)
- **15 Des**: kunci scope, repo demo + PR & CI failure contoh, kerangka pipeline. **Vertical slice malam ini.**
- **16 Des**: demo/office hours Fireworks → pipeline end-to-end kasar + dashboard kartu live
- **17 Des**: hari istirahat resmi (perbaikan ringan saja)
- **18 Des**: showcase + form submit dibuka; poles meter biaya/latensi; adaptasi kartu OpenUI utk Burn The Chat. **Deadline keputusan cadangan Standup-less (pagi).**
- **19–20 Des**: uji demo berulang, video 2 versi (Fireworks + Burn The Chat), README, siapkan posting X/LinkedIn (wajib Burn The Chat — posting hanya setelah build diterima)
- **21 Des 14:59 WIB**: DEADLINE SUBMIT kedua kompetisi

## Demo script 90 detik
1. (0–15s) PR dibuka, CI gagal — "berapa lama sampai maintainer tahu apa yang terjadi?"
2. (15–45s) Live: dashboard menerima event, 5 kartu bekerja paralel, terisi satu per satu
3. (45–75s) Zoom kartu: Test Doctor (flaky vs regresi + draft patch), Duplicate Hunter menemukan PR lama sama; meter menunjukkan biaya jauh di bawah satu model frontier
4. (75–90s) Klik assign reviewer + terapkan draft patch; kalimat "My favorite feature about Fireworks Nexus is…"

## Risiko & mitigasi
| Risiko | Mitigasi |
|---|---|
| Integrasi GitHub ribet | 1 repo demo, polling API, tanpa webhook/app |
| Output agen tidak konsisten | Format terstruktur per agen, validasi sebelum tampil, fallback teks aman |
| **Kupon Nexus belum tiba** | **Bangun pipeline dgn antarmuka model yang bisa diganti (adapter) — mulai sekarang tanpa Nexus, sambungkan saat kupon datang** |
| Kode hang/crash (pelajaran VM) | Semua batch chunked, load check, proses pendek |
| **Project sama di 2 kompetisi** | Cek rules Fireworks & Burn The Chat sebelum submit; kalau salah satu melarang → prioritas Fireworks |
| Posting X/LinkedIn wajib (Burn The Chat) | Teks posting disiapkan sejak awal |
| Hadiah perangkat ke Indonesia | Cek pengiriman & pajak sebelum mengharapkan kategori itu |

## Yang belum terverifikasi (cek segera)
1. Kupon Nexus & batas pemakaiannya (email approval belum masuk — cek inbox harian)
2. Rules dual-competition Fireworks × Burn The Chat
3. Slot kredit $100 OpenUI (150 build pertama) — masih tersedia?
4. Pengiriman & pajak hadiah perangkat Burn The Chat ke Indonesia
5. Standup-less kit yang bisa direuse: Q&A juri, struktur video, X-post template (edit konteks)

## Artifacts
- Design doc ini: /root/ci-autopsy-DESIGN.md (sumber kebenaran)
- Cadangan: /root/fireworks-standupless-DESIGN.md + /root/standupless-submission-kit.md (bagian non-kode reusable)
