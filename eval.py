"""Run the five cases in cases.json on one model and print PASS or FAIL for each.

Usage: CHAT_MODEL=minimax/minimax-m3 python3 eval.py
"""
import json
import os

from classify import DEFAULT_MODEL, ClassifyError, classify


def judge(case, result):
    """Return None if the result passes the case, else why it fails."""
    if result["category"] not in case["expected_categories"]:
        return f"category {result['category']!r}, expected {' or '.join(case['expected_categories'])}"
    if result["category"] == "unknown" and result["urgency"] != "low":
        return f"urgency {result['urgency']!r}, but unknown must be 'low' (spec behavior 6)"
    return None


def main():
    model = os.environ.get("CHAT_MODEL", DEFAULT_MODEL)
    with open("cases.json") as f:
        cases = json.load(f)
    print(f"model: {model}")
    passed = tokens_in = tokens_out = 0
    cost = 0.0
    for case in cases:
        try:
            result, usage = classify(case["input"], model=model)
        except ClassifyError as e:
            print(f"FAIL case {case['id']} ({case['purpose']}): {e}")
            continue
        tokens_in += usage.get("prompt_tokens", 0)
        tokens_out += usage.get("completion_tokens", 0)
        cost += usage.get("cost", 0.0)
        problem = judge(case, result)
        label = f"case {case['id']} ({case['purpose']}): {json.dumps(result)}"
        if problem:
            print(f"FAIL {label} -- {problem}")
        else:
            passed += 1
            print(f"PASS {label}")
    print(f"{passed}/{len(cases)} passed; tokens {tokens_in} in, {tokens_out} out; cost ${cost:.5f}")


if __name__ == "__main__":
    main()
