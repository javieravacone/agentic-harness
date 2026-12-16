# Skills

Agent skills in the `SKILL.md` format that GitHub Copilot loads on demand.

Install a skill by copying its folder to one of:

- `.github/skills/<name>/` in the work repository (project skill, shared with the team);
- `~/.copilot/skills/<name>/` (personal skill, every repository).

## Registry

| Skill | Source | Needs | Status |
| --- | --- | --- | --- |
| [Web dashboard kit: seven skills](web-dashboards.md) | [Sources, revisions and licenses](web-dashboards.md#source-and-client-review) | Text only; [Copilot instructions](../.github/copilot-instructions.md) | Client approval pending |
| [`sql-server-lineage`](sql-server-lineage/SKILL.md) | This repository | Python 3, `sqlcmd` or SSMS | Draft: script tested with fixtures; SQL scripts not yet run on a real server |
| [`data-app-frontend`](data-app-frontend/SKILL.md) | Anthropic frontend-design + Impeccable (Apache-2.0; [pins and changes](data-app-frontend/NOTICE.md)) | Text only; [install prompt](../prompts/install-data-app-frontend.prompt.md) | Draft: client approval and upload-form pilot pending |
| `archify` | Third party, [tt-a1i/archify](https://github.com/tt-a1i/archify), MIT | Node 18+, Chrome or Edge, terminal | Pending audit; not copied here |

## Third-party skill audit

Before a third-party skill enters the client environment, record:

1. Source repository, version and license.
2. Every script it runs and what it executes (shell, browser, network).
3. Network calls and how to turn them off (Archify: `ARCHIFY_UPDATE_CHECK_DISABLED=1`).
4. Files it writes and where.
5. Who approved it and when.

A skill that needs MCP, hooks or plugins does not fit the current client restrictions.
