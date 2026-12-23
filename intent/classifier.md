# Intent: Support message classifier

## Goal
A small command-line program that takes **one customer-support message**,
asks a hosted model to classify it, and prints JSON with three fields:

| Field | Allowed values |
|---|---|
| `category` | `billing`, `technical`, `sales`, or `unknown` |
| `urgency` | `low`, `medium`, or `high` |
| `reason` | one sentence explaining the category |

A five-case eval checks the program against known messages on two models,
so the comparison is written down.

## Who it is for
A support team that wants incoming messages sorted before a person reads them.
In this lab, the user is me, checking how well two models do the sorting.

## Must
1. A message that is not a support request (trivia, small talk) gets
   `unknown`. The program does not force it into a category.
2. A reply that is not valid JSON, has a value outside the allowed set, or is
   empty is reported as a failure. The program does not crash and does not
   guess a value.
3. The model is chosen with an environment variable, so the same eval runs on
   two models without code changes.
4. The API key comes from the environment and never appears in the repository.

## Out of scope
- Routing, replying to, or storing messages.
- More categories than the four above.
- A web interface.

## Revision, December 23, 2026
The October version used the categories `billing`, `technical_support`,
`account_access`, and `unknown`, with `confidence` and `reasoning` fields.
The lab's task specifies `billing`, `technical`, `sales`, and `unknown`, with
`urgency` and a one-sentence `reason`. My categories had drifted from the
task without a stated reason. This revision follows the task, as
Prof. Kousen's feedback asked.

## Approved by
Jeevan Gowda Kumaraswamy, December 23, 2026 (revision)
