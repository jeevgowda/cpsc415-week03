# Week 3: Support-message classifier and five-case eval

`classify.py` sends one customer-support message to a hosted model. It prints
JSON with a `category` (billing, technical, sales, or unknown), an `urgency`
(low, medium, or high), and a one-sentence `reason`. `eval.py` runs five test
cases on one model and prints PASS or FAIL for each. Python 3, standard
library only.

The artifact chain:
- [intent/classifier.md](intent/classifier.md): the goal, approved
- [spec.md](spec.md): the design, approved, with my correction
- the code: `classify.py`, `eval.py`, `cases.json`
- [CHECKS.md](CHECKS.md): the results, copied from [runs/](runs/)

[CLAUDE.md](CLAUDE.md) has the lab's Week 3 working rules and my team's
conventions.

## How to run
```
export OPENROUTER_API_KEY=...            # never committed
export CHAT_BASE_URL=https://openrouter.ai/api/v1
export CHAT_MODEL=minimax/minimax-m3     # or xiaomi/mimo-v2.6-flash

python3 classify.py "I was charged twice this month."   # one message
python3 eval.py                                          # the five cases
```
`CHAT_BASE_URL` and `CHAT_MODEL` have these defaults if unset. Without the
key, the program exits with "OPENROUTER_API_KEY is not set."

## The five cases
| # | Message (short) | Accepted | What it catches |
|---|---|---|---|
| 1 | update my payment method | billing | the model knows billing |
| 2 | crashes with code 500 on upload | technical | the model knows technical |
| 3 | discount for 50 licenses | sales | sales vs billing: money not yet spent vs already spent |
| 4 | billed twice after a login error | billing or technical | an honest two-way case doesn't fail for either reasonable answer |
| 5 | speed of light, 1998 World Cup | unknown, urgency low | a non-support message isn't forced into a category or marked urgent |

## Comparison
| Model | Passed | Tokens in | Tokens out | Cost |
|---|---|---|---|---|
| `minimax/minimax-m3` | 5/5 | 1,549 | 732 | $0.00106 |
| `xiaomi/mimo-v2.6-flash` | 5/5 | 764 | 294 | $0.00014 |

Both models passed every case and differed only on urgency. On case 1,
minimax said `low` and mimo said `medium`. On case 4, minimax said `high` and
mimo said `medium`. Both are judgment calls the spec leaves open; details are
in CHECKS.md.

The other difference is cost. For the same prompts, minimax used about twice
the tokens and cost about 7.5 times as much. Its output count (about 146
tokens per case, for replies of about 40 visible tokens) suggests hidden
reasoning. These runs don't show that reasoning, so it's an inference, not a
measurement.

## My spec correction
The draft spec checked only that `urgency` was one of low, medium, or high,
so a model could call a trivia question `high` and still pass. I added
behavior 6: a message classified `unknown` must have urgency `low`, because a
message that isn't a support request has nothing urgent in it. `eval.py`
enforces this on every case (`judge`, line 15).

## Why these categories and these models
**Categories.** billing, technical, sales, and unknown are the lab's four. They
split a support inbox by who answers it:
- billing staff for money already spent
- engineers for things that are broken
- sales for money not yet spent

`unknown` is there so that a message that fits none of them isn't forced into
the closest one; without it, case 5 would have to come out wrong. My October
version used `technical_support` and `account_access` and had no urgency.
That drifted from the task without a reason, so this version follows the lab.

**Models.** `minimax/minimax-m3` is the class model and my team's default.
`xiaomi/mimo-v2.6-flash` is the lab's second model: it comes from a different
company and costs about half as much per token. Comparing them answers the
question that matters for a classifier like this: does the cheaper model do
the job? On these five cases it does, at about one seventh of the cost. The
October model, `anthropic/claude-3.5-haiku`, now returns HTTP 404 on
OpenRouter ([runs/anthropic_claude-3.5-haiku.txt](runs/anthropic_claude-3.5-haiku.txt)),
so it couldn't be kept.

## The JSON extraction line
```python
start, end = text.find("{"), text.rfind("}")      # classify.py line 34
return json.loads(text[start:end + 1])            # classify.py line 38
```
Models are told to reply with only JSON, but some wrap it in a ```` ```json ````
fence or add a sentence before or after it. `find("{")` locates the first
opening brace and `rfind("}")` the last closing brace. The slice
`start:end + 1` keeps everything between them, including the closing brace,
which is why it says `+ 1`. That drops any fence or prose on either side
without having to know what form it takes.

If there is no brace, or what's between the braces isn't valid JSON, the
program raises `ClassifyError("not JSON: ...")`. The case is reported as
FAIL, with no crash and no guess. `check_fields` then rejects any value
outside the allowed sets, so `"category": "general"` is a failure and is
never mapped to something nearby.

The October version stripped only a leading ```` ```json ```` and a
trailing ```` ``` ````, so a reply like "Sure! {...}" would have failed
to parse.

## Harness
Built with Claude Code in VS Code (Claude Opus 5.5) on December 23, 2026,
as a regrade of the October submission (tag `week03-submitted`).
