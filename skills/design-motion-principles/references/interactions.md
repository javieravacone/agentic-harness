# Motion for reports

Use these starting points, not mandatory brand tokens. Tune against the rendered report.

| Interaction | Initial treatment | What to verify |
| --- | --- | --- |
| Period change | Retarget the bar and its reference mark together, about 240 ms, `cubic-bezier(.2,.8,.2,1)` | A second change continues from the visible state. The last selection wins. |
| Inspect a month | Short opacity transition and at most 2 px of movement, about 100 ms | Scrubbing never leaves an old tooltip covering a new value. Focus and tap expose the same data. |
| Open a row | Rotate the chevron in 160 ms; reveal detail near the row in about 180 ms | The selected row remains distinct after the pointer leaves. Highlighting never changes a quantitative mark. |
| Navigate | Move the active indicator with a transform in about 160 ms. Give scrolling one owner. | One click reaches the section below the sticky header. Back works. Interacting with detail does not highlight Overview. |

Prefer transform and opacity. Put optional motion behind `prefers-reduced-motion: no-preference`; in the static path, expose the final content and focus immediately. A keyboard user must not wait through a smooth scroll. Test input switching on hybrid devices.

Text-only adaptation of Kyle Zantos's Design Motion Principles, with timings from the synthetic dashboard. No external animation library or report generator is needed.
