# Motion: feedback, not decoration

Adapted and rewritten from Impeccable's `animate.md` and Anthropic frontend-design for constrained data-app sessions; see [source notices](../NOTICE.md).

First describe the change without movement. Keep that static version readable and complete. Add a transition only when it clarifies the relationship between the user's action and its result.

| Interaction | Default | Reduced-motion equivalent |
| --- | --- | --- |
| Expand a phase or details row | Use the existing disclosure control and transition token; keep its target in place. | Reveal the same content immediately, announcing the expanded state through the native control. |
| Submit a file | Change the adjacent label to the actual operation, such as “Validating file”. Use the existing busy indicator only while it is true. | Keep the text status without requiring rotation or translation to convey progress. |
| Confirm or reject | Keep confirmation or recovery text near the initiating control. A short emphasis may reinforce it. | Display the same message and next action without movement or flashing. |

Prefer the existing timing token. If there is no token, keep it static unless a transition is justified; roughly 100–150 ms for immediate feedback is a starting point, not a requirement. Respect the effective `prefers-reduced-motion` setting. No page-load choreography, animated table refresh, staggered rows, or new motion library. In a constrained remote display, a clear static state is preferable to a stuttering transition.
