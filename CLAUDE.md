# Project conventions

## What this repository is
Week 3 lab: a program that classifies one customer-support message with a
hosted model and prints JSON with `category`, `urgency`, and a one-sentence
`reason`, plus a five-case eval run on two models. The design is in
[spec.md](spec.md) and the goal in [intent/classifier.md](intent/classifier.md).

## Commands
```
# classify one message (needs OPENROUTER_API_KEY)
python3 classify.py "I was charged twice this month."
# run the five-case eval on one model
export CHAT_BASE_URL=https://openrouter.ai/api/v1
export CHAT_MODEL=minimax/minimax-m3
python3 eval.py
```

## Conventions
My Team Project 1 team is Kuany Kuany, Abdel-Rhamane Sidally Toure, and me
(`Kuany4953/Product-listing-generator`). The notes from the Week 3 team
exercise were not recorded; these conventions are the ones our team repository
uses:
- **Language:** Python 3.
- **Default model:** `minimax/minimax-m3`, with `xiaomi/mimo-v2.6-flash` as
  the second model, both through OpenRouter.
- **File names:** lowercase module names, one file per component
  (`classify.py`, `eval.py`); data in `cases.json`.
- The only key is `OPENROUTER_API_KEY`, read from the environment.

## Working rules

For an introductory lab, follow its explicitly assigned stages; the full chain below applies to major projects. Week 1 uses its own minimal repository.

- Write or update `intent/` and `spec.md` before code. Get `plan.md` approved before implementing.
- One feature per branch and pull request. Never push to `main` directly.
- Never commit `.env` or `.claude/settings.local.json`.
- This is the Week 3 introductory lab. Stages assigned: intent and spec.
  No plan.md, no branches or pull requests. Commit to main.
- Standard library only, except that Java may add one JSON library jar.

## Common mistakes
Things the agent got wrong before and must not repeat.
- **Categories that drifted from the task.** The October version used
  `technical_support` and `account_access` instead of the lab's `technical`
  and `sales`, and had no `urgency`. The categories are the lab's.
- **A second model with no exact name.** "Nemotron / GPT-4o-mini" is not a
  model. Every run names its model slug exactly.
- **One failure described three ways and marked Pass.** Each case gets one
  result per model, copied from the eval's output.
