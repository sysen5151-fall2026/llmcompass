# ADR-0016: LLM Compass runs on one laptop and is not hosted online

Status: Accepted (team, 2026-12-07)

Context: ADR-0001 chose Supabase for the database and Netlify for hosting. ADR-0005 replaced
Supabase with SQLite, but no ADR recorded that hosting changed too. Nothing was ever deployed: the
app runs on one laptop at `127.0.0.1:5050`, with LM Studio at `127.0.0.1:1234` (docs/deployment.md).

Decision: The product runs on a single laptop. The language model runs locally in LM Studio, and an
app hosted online could not reach it (Form report). Hosting the app would mean hosting the model
too, which goes against our trade study's choice of a local model that keeps requirement text on
the machine and has no per-request cost. A local setup also lets a grader run the whole product
from the repository. We kept the hosting asset in the model, marked "not built".

Model entities affected: the hosting asset in the physical architecture (Form report section 2.3),
now marked "not built".

Note (2026-12-18): a static, read-only walkthrough is published on Netlify (`tools/build_demo_site.py`;
deployed on each push to `main` by `.github/workflows/deploy-demo.yml`, or by Netlify itself via
`netlify.toml`). It is built from the pages the app served in the 2026-12-16 capture run
(`docs/ch16/screenshots/`), with forms disabled. It does not run the app or call the model, so this
decision stands: the product runs on one laptop and the hosting asset stays "not built".
