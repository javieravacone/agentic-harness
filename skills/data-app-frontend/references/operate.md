# Operational UI: tables, filters and forms

Adapted and rewritten from Impeccable's `operate.md` and Anthropic frontend-design for existing data apps; see [source notices](../NOTICE.md).

Start with the decision the user is trying to make. Match the component, density, spacing and typography already used by a comparable workflow. Do not create a new token system to fix one control.

| Surface | Keep useful information visible | Check with a realistic example |
| --- | --- | --- |
| Data table | Label units and periods; align comparable numbers and keep headers associated with their cells. Use disclosure for hierarchy rather than a card per row. | Narrow the viewport or increase zoom: the row label must stay identifiable. Missing, zero and independently reported totals must not become interchangeable. |
| Filter | Keep the label and selected value visible. Preserve the filter and focus when results update. | A query with no matches says what was filtered and offers a clear way back. Distinguish this from a dataset that has never been loaded. |
| Form or upload | Use persistent field labels and a verb that names the operation. Show busy, success and recoverable error as **text**, not color alone. | Use the keyboard from selection to submission and recovery. Identify the failing input and what the user can do next. Do not discard valid inputs gratuitously. |

Use the existing focus, contrast, disabled and status-announcement primitives. A spinner is not a status message, a tooltip is not a field label, and a toast should not be the only record of a failed upload. If current components cannot express a state, report that gap; do not fake it with an animation.
