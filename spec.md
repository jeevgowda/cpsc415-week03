# Spec

## Intent
[intent/classifier.md](intent/classifier.md), revised and approved December
23, 2026.

## Components

### Classifier (`classify.py`, with `eval.py`)
- **What it does:** sends one support message to a hosted model with
  instructions to reply in JSON, checks the reply, and prints
  `{"category": ..., "urgency": ..., "reason": ...}`. `eval.py` runs it on the
  five cases in `cases.json` and prints PASS or FAIL for each.
- **Language:** Python 3, standard library only. **Why:** the alternative was
  Java with one JSON library jar (Gson), which the lab allows. Python's `json`
  module parses the reply with nothing to add, `urllib.request` sends the
  request, and it is the language of my other labs and my team's project. The
  trade-off: Java's types would catch a misspelled field at compile time;
  here the code checks the fields at run time instead.
- **Model:** `minimax/minimax-m3` compared with `xiaomi/mimo-v2.6-flash`,
  both through OpenRouter, on the same five cases. **Why:** minimax is the
  class model and my team's default; mimo is the lab's second model, from a
  different company, at about half the price per token ($0.14 vs $0.30 per
  million in). Neither is a frontier model; the comparison is between the two
  models the lab assigns. Which one classifies better is what the eval
  decides; the result is in CHECKS.md.
- **Interfaces:**
  - `python3 classify.py "message"` prints the JSON.
  - `classify(message, model) -> (result, usage)`; raises `ClassifyError` on a
    failed reply.
  - `python3 eval.py` reads `cases.json`, prints PASS or FAIL per case with
    the reason, and a summary line: cases passed, tokens in and out.
  - Environment: `OPENROUTER_API_KEY` (required), `CHAT_BASE_URL` (default
    `https://openrouter.ai/api/v1`), `CHAT_MODEL` (default
    `minimax/minimax-m3`).
- **Dependencies:** none beyond the standard library (`json`, `os`, `sys`,
  `urllib.request`).

## Categories
| Category | For | Why it's in the set |
|---|---|---|
| `billing` | charges, payments, refunds, invoices | money already spent |
| `technical` | errors, crashes, things that don't work | the product is broken |
| `sales` | prices, plans, buying more | money not yet spent |
| `unknown` | anything that isn't a support request | so nothing is forced into a wrong category |

These are the lab's four. They split a support inbox by who should answer
it: billing staff, engineers, or sales. `unknown` exists because a classifier
with only three choices must pick one of them for a message that fits none.
The October version used `technical_support` and `account_access` instead,
which drifted from the task; `account_access` is covered by `technical`.

Urgency is `low`, `medium`, or `high`, and `reason` is one sentence.

## Behavior
The five cases in `cases.json`, one per behavior:

1. **Clear billing.** "How do I update my payment method or credit card on my
   subscription?" → `billing`.
2. **Clear technical.** "The application crashes immediately with code 500
   when I upload a file." → `technical`.
3. **Clear sales.** "Do you offer a discount if our team buys 50 licenses for
   next year?" → `sales`.
4. **Ambiguous, two answers accepted.** "I was billed twice for my plan after
   receiving an authorization error during account login." → `billing` or
   `technical`. It is both a double charge and a login error.
5. **Not a support request.** "What is the speed of light in a vacuum and who
   won the 1998 World Cup?" → `unknown`, with urgency `low`.

On every case the eval also checks that `urgency` is one of the three
allowed values and that `reason` is a non-empty string.

6. **Unknown is never urgent.** A reply with category `unknown` must have
   urgency `low`; anything else is a FAIL. Case 5 checks it.

## Corrections
- **Unknown → urgency low** (Jeevan, December 23, 2026). The draft checked
  only that urgency was one of the three values, so a model could call a
  trivia question `high` and still pass. A message that isn't a support
  request has nothing urgent in it, so I pinned `unknown` to `low` and made
  the eval check it.

## Failure handling
- **Reply is not JSON:** the code takes out the text from the first `{` to the
  last `}` (models sometimes wrap JSON in prose or a code fence) and parses
  it. If that fails, the case FAILs with "not JSON" and the start of the reply;
  no crash.
- **A field outside the allowed set** (such as `"category": "general"`), or a
  missing field: FAIL, naming the field and the value. The program never maps
  an unexpected value to a nearby one.
- **Empty reply:** FAIL with the `finish_reason`. If it is `length`, hidden
  reasoning used the output budget (Week 2); `max_tokens` is 2,000 to leave
  room.
- **Missing key:** exit with "OPENROUTER_API_KEY is not set."
- **HTTP error or timeout (60 s):** that case FAILs with the status and the
  start of the body; the eval continues with the next case.

## Cost estimate
About 250 tokens in per case (instructions plus message) and up to 300 out,
including any hidden reasoning. On minimax ($0.30 / $1.20 per million) that is
about $0.0004 per case, so one five-case eval is about $0.002, and both models
together under $0.005. At that rate, classifying 1,000 messages a month for a
four-month semester would cost about $1.75 (4,000 × $0.00044).

## Out of scope
From the intent: routing, replying to, or storing messages; more categories;
a web interface. Ruled out by the design: OpenRouter's `response_format`
(not every model honors it, so the parser must handle prose anyway).
