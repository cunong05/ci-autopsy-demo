# CI Autopsy — demo repo
Vertical slice D1: 1 PR → CI gagal nyata → CLI triase (`cli/autopsy.py --pr <N>`) → kartu Triage JSON + dashboard 1 file (`dashboard/index.html`).
Provider model SWAPPABLE: default = HEURISTIC lokal (rule-based). Nexus stub siap (config `provider=nexus`).


> **Catatan CI:** `.github/workflows/ci.yml` ada di local & siap push, tapi token gh
> (OAuth cunong05) butuh scope `workflow` (`gh auth refresh -s workflow`) untuk push file
> workflow. Sampai itu dilakukan, CI merah pada PR demo disimulasikan nyata via
> commit status `CI / unittest` (failure) pada head SHA PR.
