---
agent: 'agent'
description: 'Install one reviewed, text-only data-app-frontend skill from a local catalog into one approved Copilot skill location.'
---

# Install the data-app frontend design skill

Paste from this heading into Copilot inside the intended environment. Install **one** skill, `data-app-frontend`, from an approved local copy of this catalog. The Anthropic and Impeccable guidance is already adapted inside it; do not install either upstream package. Do not fetch URLs, install software, change settings or policies, create agents/hooks/MCP servers, run an engine, or edit application code. Do not commit or push.

1. **Find the source, read-only.** Locate `skills/data-app-frontend/` in the approved catalog. If it is unavailable, ask for the approved local checkout or the exact package via an approved transfer; stop rather than downloading or recreating it. Review `SKILL.md`, the notice and the manifest below. Require all files to be regular text files and require the folder name to match the `name: data-app-frontend` header. Refuse links/junctions, missing files or unexpected files; do not copy a whole checkout.
2. **Select one destination.** Ask whether this is a personal trial (`%USERPROFILE%\.copilot\skills\data-app-frontend\` on the Windows host running Copilot) **or** a team installation (`.github/skills/data-app-frontend/` in the actual frontend repository, not its container folder). Confirm the selected host, workspace, supported discovery location and authority for the chosen scope. If both copies would be active or the target is ambiguous, stop and ask. Do not work around a policy denial.
3. **Preview without writing.** Show the resolved source, destination and relative file list. Require distinct source/destination and no redirection through a link or junction. If the complete destination matches the manifest and bytes, report *already installed* and write nothing. On any partial, different or unexpected destination content, report the differences and stop; no merge, overwrite or deletion.
4. **Copy only after explicit approval.** Ask for approval of the exact destination and copies, including any missing parent directories. Each terminal command, if needed, needs its own approval; prefer approved file tools. Copy the listed files without clobbering existing files, preserving the relative `references/` directory, license and notice. Copy `SKILL.md` last. If state changes or copying is interrupted, stop and report partial state; do not activate or clean up automatically.
5. **Verify and hand off.** Compare the installed file list and contents with the source (byte comparison or approved checksums). In a fresh chat on the selected runtime, check whether `/data-app-frontend` appears and invoke the read-only pilot from `references/upload-pilot.md`. Ask the user to do this UI check if necessary. Report copying, discovery, invocation, and actual UI behavior separately; mark unperformed checks pending. Installing the skill does not authorize the pilot to edit the form.

## Package manifest (paths relative to the skill folder)

- `SKILL.md`
- `LICENSE.txt`
- `NOTICE.md`
- `references/operate.md`
- `references/animate.md`
- `references/upload-pilot.md`
