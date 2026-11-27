# Pilot: file-upload feedback

In a fresh Copilot session in the frontend workspace, invoke the skill explicitly if supported:

> /data-app-frontend Review only the upload form. Cite one comparable screen, the existing component and its style tokens. Show how a keyboard user and a user with reduced motion can distinguish processing, success and error. Propose the smallest change before editing. Do not change the backend, global theme or dependencies.

**Proposal checkpoint:** expect repository citations and a before/after state sketch, not a new palette or a redesign. A plan or skill-picker entry proves neither that the UI changed nor that it works.

After a separately approved implementation, use synthetic accepted and rejected files with the existing non-production test path. A human can perform the checks when no approved UI driver is available:

| Action | Observable result |
| --- | --- |
| Tab to the file selector and submit with the keyboard | Label, visible focus and next focus position remain understandable; controls do not jump away from the user. |
| Start processing an accepted file | The real busy state is named; there is no invented percentage. Success appears only after acceptance, not just file selection. |
| Submit a rejected file, then correct it | The failing input and recovery action are clear without color. The user can correct the file without restarting the whole task. |
| Repeat with reduced motion enabled in the approved browser | The same states, actions and feedback are available without relying on spatial movement. |

Record the actual action, expected result and observed result. Mark checks **passed**, **failed** or **not run**; if all you could do was review the proposal, leave runtime checks **not run**. No screenshot or external service is required by this pilot.
