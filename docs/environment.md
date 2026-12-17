# Environment / Toolchain

The toolset in the build, the original choices (ADR-0001) and tool ownership are kept in one place:
README "Toolset" and "Team & tool ownership" (updated 2026-12-16). Versions and terms of use:
`docs/ch13/acquisition-supply.md`. What runs where: `docs/deployment.md`.

## Repo access (as of last check)

- GitHub org: `sysen5151-fall2026`
- Repo: `llmcompass`
- Collaborators: allyannap, DanielDistor, KhaiXin30, charlie111801-lyc, turkhan1
- Branch protection on `main`: **on** since 2026-12-16. A branch ruleset requires a pull request with 1
  approval and a passing `test` check, and blocks force pushes and deletion
  (`docs/ch16/configuration-management.md` §3).
