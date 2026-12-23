"""Classify one customer-support message with a hosted model.

Usage: python3 classify.py "message"
Prints {"category": ..., "urgency": ..., "reason": ...}. See spec.md.
"""
import json
import os
import sys
import urllib.error
import urllib.request

CATEGORIES = ("billing", "technical", "sales", "unknown")
URGENCIES = ("low", "medium", "high")
DEFAULT_BASE_URL = "https://openrouter.ai/api/v1"
DEFAULT_MODEL = "minimax/minimax-m3"

INSTRUCTIONS = """You classify one customer-support message.
Categories:
- billing: charges, payments, refunds, invoices (money already spent)
- technical: errors, crashes, things that don't work
- sales: prices, plans, buying more (money not yet spent)
- unknown: anything that is not a support request
Urgency is low, medium, or high. A message in category unknown has urgency low.
Reply with only a JSON object, no other text:
{"category": "<billing|technical|sales|unknown>", "urgency": "<low|medium|high>", "reason": "<one sentence>"}"""


class ClassifyError(Exception):
    """The model's reply could not be used (spec.md, Failure handling)."""


def extract_json(text):
    """Parse the JSON object in a reply, ignoring any prose or code fence around it."""
    start, end = text.find("{"), text.rfind("}")
    if start == -1 or end < start:
        raise ClassifyError(f"not JSON: {text[:80]!r}")
    try:
        return json.loads(text[start:end + 1])
    except json.JSONDecodeError:
        raise ClassifyError(f"not JSON: {text[:80]!r}") from None


def check_fields(result):
    """Raise ClassifyError if a field is missing or outside its allowed set."""
    if not isinstance(result, dict):
        raise ClassifyError(f"not a JSON object: {result!r}")
    for field, allowed in (("category", CATEGORIES), ("urgency", URGENCIES)):
        value = result.get(field)
        if value not in allowed:
            raise ClassifyError(f"{field} out of set: {value!r}")
    reason = result.get("reason")
    if not isinstance(reason, str) or not reason.strip():
        raise ClassifyError(f"reason missing or empty: {reason!r}")
    return {"category": result["category"], "urgency": result["urgency"],
            "reason": reason.strip()}


def classify(message, model=None, base_url=None):
    """Return (result, usage) for one message. Raises ClassifyError on a bad reply."""
    api_key = os.environ.get("OPENROUTER_API_KEY")
    if not api_key:
        sys.exit("OPENROUTER_API_KEY is not set.")
    model = model or os.environ.get("CHAT_MODEL", DEFAULT_MODEL)
    base_url = base_url or os.environ.get("CHAT_BASE_URL", DEFAULT_BASE_URL)
    body = {
        "model": model,
        "messages": [{"role": "system", "content": INSTRUCTIONS},
                     {"role": "user", "content": message}],
        "temperature": 0,
        "max_tokens": 2000,
        "usage": {"include": True},
    }
    request = urllib.request.Request(
        base_url.rstrip("/") + "/chat/completions",
        data=json.dumps(body).encode("utf-8"),
        headers={"Authorization": f"Bearer {api_key}",
                 "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            data = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        raise ClassifyError(f"HTTP {e.code}: {e.read().decode('utf-8', 'replace')[:120]}") from None
    except (urllib.error.URLError, TimeoutError) as e:
        raise ClassifyError(f"request failed: {e}") from None
    usage = data.get("usage", {})
    choice = (data.get("choices") or [{}])[0]
    content = (choice.get("message") or {}).get("content") or ""
    if not content.strip():
        raise ClassifyError(f"empty reply, finish_reason={choice.get('finish_reason')!r}")
    return check_fields(extract_json(content)), usage


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit('usage: python3 classify.py "message"')
    try:
        result, _ = classify(sys.argv[1])
    except ClassifyError as e:
        sys.exit(f"classification failed: {e}")
    print(json.dumps(result, indent=2))
