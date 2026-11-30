# Project context

- Primary computation workspace: `ubuntuA6000:/mnt/sda/ubuntu/lkx/papers/paper_fur`.
- Local source and delivery mirror: `E:\0-paper_projects\paper_fur`.
- Run remote commands with `scripts/remote.ps1`; keep the existing SSH reverse proxy tunnel on port 17891 alive for downloads. Do not start duplicate reverse forwards.
- User requirements are in `references/RESEARCH_BRIEF_V1.md`. Complete an actual V1 experiment, including EnergyPlus, raw results, figures, and a factual report.
- V2 continuation requirements are in `references/v2/RESEARCH_BRIEF_V2.md`. Preserve V1; run V2 in its own module, configuration, experiment and report directories. Distinguish official inference, mechanism adaptations, partial compatibility checks and deferred candidates.
- V3 requirements are in `references/v3/RESEARCH_BRIEF_V3.md`. Preserve frozen V1/V2 and V3 inference files; record any later scientific revision explicitly. Keep raw V3 data, hypotheses, graphs and simulation outputs on the server. Synchronize only key code, lightweight models, compact results, figures and reports to Git/local delivery.
- V4 requirements are in `references/v4/RESEARCH_BRIEF_V4.md`. Work on `research/v4`; preserve the frozen V4 inference/models and all earlier versions. Separate information availability, candidate coverage, classifier adaptation and fixed-pool knowledge effects. Record actual failures and inactive constraints. Keep V4 raw geometry, hypotheses, graphs, IDF/SQL and hourly simulation outputs on the server; synchronize only key code, configurations, compact metrics, qualitative figures and reports.
- Preserve upstream code and raw data; record adaptations separately. Never treat a proposed implementation, synthetic prediction, or failed simulation as a measured result.
- Inference may read only observed geometry. Ground truth, original uncorrupted geometry, and defect labels must stay outside reconstruction code.
- Keep buildings and all their corruptions within one split; group duplicate source cases together.
- Use fixed seeds, explicit versions, checksums, case-level logs, and reproducible scripts. Save failures as well as successes.
