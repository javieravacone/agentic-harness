# Dashboard development: token usage and cost

Building and testing this [dashboard](../README.md) used **101,602,085 tokens** across one conversation and seven subagents. At the API rates below, that would cost approximately **USD 126–128**. This is an estimate, not an invoice or a cost of running the dashboard.

The snapshot covers December 8–17, 2026, including design, implementation, documentation and verification. It stops before the question about token usage, so it excludes the calculation and publication work. The dashboard's synthetic CHF expenses are unrelated.

## What the session counters recorded

| Scope | New input | Cached input | Output | Reasoning | Total |
| --- | ---: | ---: | ---: | ---: | ---: |
| Main conversation | 3,150,573 | 94,118,232 | 260,582 | 94,957 | 97,624,344 |
| Seven subagents | 366,478 | 3,551,989 | 28,878 | 30,396 | 3,977,741 |
| **Total** | **3,517,051** | **97,670,221** | **289,460** | **125,353** | **101,602,085** |

**96.52% of input came from cache.** When a request repeats the beginning of an earlier prompt, the model can reuse work on those tokens. For example, reading the same 10,000-token prefix from cache five times adds 50,000 cached tokens without adding any new code. At Standard rates, those reads cost USD 0.02 instead of USD 0.40 as new input.

## How to reproduce the estimate

The [OpenAI API pricing table](https://developers.openai.com/api/docs/pricing/) lists these short-context Standard rates per million tokens for GPT-6.2 Astra and GPT-6.3 Astra: **USD 8** for new input, **USD 0.40** for cached input and **USD 40** for output. The recorded calls were below the 272,000-input-token threshold. The calculation uses the [GPT-6.2 Astra Ultrafast](https://developers.openai.com/api/docs/models/gpt-6.2-astra/) multiplier of **3×** for this period.

OpenCode reports reasoning separately. Count it once at the output rate: `289,460 + 125,353 = 414,813`. There were no cache writes.

```text
USD = multiplier × (8 × new input + 0.40 × cached input + 40 × combined output) / 1,000,000
```

| Pricing mode | New input | Cached input | Combined output | Estimated USD |
| --- | ---: | ---: | ---: | ---: |
| Standard (1×) | 1,982,823 | 77,635,021 | 367,976 | 61.64 |
| Ultrafast (3×) | 1,386,891 | 20,007,936 | 45,274 | 62.73 |
| Mode not recorded (1×–3×) | 147,337 | 27,264 | 1,563 | 1.25–3.76 |
| **Total** | **3,517,051** | **97,670,221** | **414,813** | **125.62–128.12** |

The 788 recorded steps account for 100,735,741 tokens. Four context summaries add 690,180. The remaining 176,164 tokens appear in the session totals without a pricing mode, so the range prices them at both rates. Totals are rounded after summing.

OpenCode showed USD 0 in its local cost field, with no model prices configured in its catalog. Only the provider's billing records can confirm an actual charge or how much a subscription covered.
