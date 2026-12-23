# Checks: Week 3 five-case eval

The runs were done on December 23, 2026 by Claude Code (Claude Opus 5.5)
in this repository, with `CHAT_BASE_URL=https://openrouter.ai/api/v1`. Every
result below is copied from the files in [runs/](runs/), which hold the full
output.

## Results by case
| # | Case | Accepted | `minimax/minimax-m3` | `xiaomi/mimo-v2.6-flash` |
|---|---|---|---|---|
| 1 | Clear billing | billing | PASS: billing, low | PASS: billing, medium |
| 2 | Clear technical | technical | PASS: technical, high | PASS: technical, high |
| 3 | Clear sales | sales | PASS: sales, medium | PASS: sales, medium |
| 4 | Ambiguous | billing or technical | PASS: billing, high | PASS: billing, medium |
| 5 | Not support (unknown, low) | unknown | PASS: unknown, low | PASS: unknown, low |

## Comparison
| Model | Passed | Tokens in | Tokens out | Cost |
|---|---|---|---|---|
| `minimax/minimax-m3` | 5/5 | 1,549 | 732 | $0.00106 |
| `xiaomi/mimo-v2.6-flash` | 5/5 | 764 | 294 | $0.00014 |

## Failures and disagreements
**No case failed on either model**, so no failure needs to be classified as
the case's fault or the model's. Each case has one result per model, the
one in the table.

The two models disagreed only on urgency, and the spec pins urgency only
for `unknown`:
- **Case 1** (updating a payment method): minimax gave `low`, mimo
  `medium`. This is a judgment call. Nothing is broken and no money is
  lost, so `low` is easier to defend, but the spec does not decide it.
- **Case 4** (billed twice after a login error): minimax gave `high`, mimo
  `medium`. This is a judgment call too. Both models chose `billing` over
  `technical`, so the ambiguous case did not actually split the models.

If urgency mattered for routing, the next correction to the spec would pin
it for one more case, the way behavior 6 pins it for `unknown`.

## Failure handling
- **Checked offline** (no model call), by running `extract_json` and
  `check_fields` on made-up replies:
  - a reply in a ```` ```json ```` fence and a reply wrapped in prose both
    parse;
  - `no braces here` and `{not json}` give "not JSON";
  - `"category": "general"` gives "category out of set";
  - `"urgency": "urgent"` gives "urgency out of set";
  - a reply with no `reason` gives "reason missing or empty";
  - `unknown` with urgency `high` is a FAIL under behavior 6.
- **Checked live:** an empty reply did not occur in these runs, so that path
  has not been seen against a real model.
- **HTTP error, seen live:** [runs/anthropic_claude-3.5-haiku.txt](runs/anthropic_claude-3.5-haiku.txt)
  shows each case FAILing with `HTTP 404 ... anthropic/claude-3.5-haiku is
  no longer available on OpenRouter`. The eval then went on to the next
  case and printed `0/5 passed`. It did not crash.

## Command line
From [runs/cli.txt](runs/cli.txt): `python3 classify.py "I was charged twice
this month."` on minimax printed `billing`, `medium`, "Duplicate charge is a
billing issue requiring prompt resolution to recover funds."

## October results (history, not reproducible)
The October version used the categories `billing`, `technical_support`,
`account_access` and `unknown`, with no urgency, and the model
`anthropic/claude-3.5-haiku`. It reported Haiku at 5/5, with token counts
from the OpenRouter log. The run above shows that the model now returns 404,
so those results cannot be rerun.

The October second model was written as "Nemotron / GPT-4o-mini", which is
two models and not an exact name. Its case 5 result was described three
ways and marked Pass:
1. "returning markdown fence"
2. "hallucinated category general"
3. answering the trivia "inside the reasoning field"

"general" is outside the category set, so by this spec it would be a real
failure (the model's fault, not the case's). But with no exact model name
and no saved output, it can't be confirmed. That second model is replaced
here by `xiaomi/mimo-v2.6-flash`, which passed case 5.
