# ADR-0016: The product runs on one laptop; nothing is hosted

Status: Accepted (team, 2026-12-07)

Context: ADR-0001 chose Supabase (PostgreSQL) for storage and Netlify for hosting. ADR-0005 replaced
Supabase for storage only. Nothing was ever deployed to Netlify or Supabase: the app runs on one
laptop at `127.0.0.1:5050`, with LM Studio at `127.0.0.1:1234` and SQLite files in `data/`
(`docs/deployment.md`). No ADR records the hosting change. Until 2026-12-07 the README Toolset table
and `docs/environment.md` still listed Supabase and Netlify; both now name SQLite and the laptop.

Decision: LLM Compass runs on a single laptop and was not deployed online. The app runs locally
(127.0.0.1), and SQLite replaced Supabase as the database. We made this choice because the language
model runs locally in LM Studio, and an app hosted online could not reach a model running on a
laptop (Form report). Hosting the app would also mean hosting the model. This would go against our
trade study's choice of a local model that keeps requirement text on the machine and has no
per-request cost. A local setup also lets a grader run the full product from the repository on one
machine. We kept the hosting asset in the model but marked it "not built," so the design option
stays on record while the model shows what was actually built.

Model entities affected: the hosting asset in the physical architecture (Form report section 2.3),
now marked "not built".