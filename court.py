import os
import sys
import json
import time
import urllib.request
import urllib.error

PRECEDENTS_FILE = "precedents.json"

def init_precedents():
    if not os.path.exists(PRECEDENTS_FILE):
        with open(PRECEDENTS_FILE, "w", encoding="utf-8") as f:
            json.dump([], f, indent=2)

def load_precedents():
    init_precedents()
    try:
        with open(PRECEDENTS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return []

def save_precedent(case):
    precedents = load_precedents()
    precedents.append(case)
    with open(PRECEDENTS_FILE, "w", encoding="utf-8") as f:
        json.dump(precedents, f, indent=2)

def call_llm(prompt):
    import json, os, sys, time, urllib.request, urllib.error
    model = "gemini-3.5-flash-lite"
    base = os.environ.get("GATEWAY_URL", "").rstrip("/")
    if base:
        url = f"{base}/v1beta/models/{model}:generateContent"
    else:
        api_key = os.environ.get("GEMINI_API_KEY")
        if not api_key:
            print("Set GATEWAY_URL (on a Sprite) or GEMINI_API_KEY (local testing).")
            sys.exit(1)
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
    body = json.dumps({"contents": [{"parts": [{"text": prompt}]}]}).encode()
    waits = [2, 5, 10, 20]
    for attempt in range(len(waits) + 1):
        req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                data = json.loads(r.read().decode())
            return data["candidates"][0]["content"]["parts"][0]["text"]
        except urllib.error.HTTPError as e:
            if e.code in (429, 503) and attempt < len(waits):
                print("model busy, retrying...")
                time.sleep(waits[attempt])
                continue
            print(f"LLM API Error ({e.code}): {e.read().decode()}")
            sys.exit(1)


def find_relevant_precedents(dispute, precedents, limit=2):
    if not precedents:
        return []
    
    dispute_words = set(dispute.lower().split())
    scored = []
    
    for p in precedents:
        text = f"{p.get('name', '')} {p.get('dispute', '')} {p.get('holding', '')}".lower()
        words = set(text.split())
        overlap = len(dispute_words.intersection(words))
        scored.append((overlap, p))
        
    scored.sort(key=lambda x: x[0], reverse=True)
    
    # Return top matches
    return [p for score, p in scored[:limit] if score > 0] or precedents[:1]

def generate_case_name(dispute):
    words = [w.strip('.,!?;"\'') for w in dispute.split() if len(w) > 3]
    subject = words[0].capitalize() if words else "Patron"
    return f"{subject} v. The Espresso Machine"

def main():
    if len(sys.argv) < 2:
        print("Usage: python court.py \"<petty coffee shop dispute>\"")
        sys.exit(1)

    dispute = sys.argv[1]
    precedents = load_precedents()
    relevant = find_relevant_precedents(dispute, precedents)

    precedents_text = ""
    if relevant:
        precedents_text = "Relevant Precedents:\n"
        for p in relevant:
            precedents_text += f"- Case #{p.get('case_number')}: {p.get('name')} | Dispute: {p.get('dispute')} | Holding: {p.get('holding')}\n"
    else:
        precedents_text = "No prior direct precedents found. Establish a new baseline."

    prompt = f"""
You are the stern, deadpan judge of the Coffee Shop Court. Adjudicate the following petty coffee shop dispute.
You MUST cite at least one precedent by case number and name if available, like "Per Laptop Squatter v. The Public, Case #3".
The case name must be in the exact format "Plaintiff v. Defendant" (for example, "The Regular v. The Barista") and must never contain the words "Case" or "#" or any number.

{precedents_text}

Current Dispute: "{dispute}"

In the ruling, cite precedents exactly in the form "Per <name>, Case #<number>". Keep the tone absurd but harmless: no terrorism, violence, or real-world crimes.

Reply with ONLY a JSON object, no markdown fences, with exactly these keys:
{{"name": "Plaintiff v. Defendant", "ruling": "2-3 deadpan sentences", "holding": "one punchy line"}}
"""

    print(" gavel sounds ... consulting the coffee ground archives ...\n")
    response_text = call_llm(prompt)

    # Simple parsing of response
    case_name = generate_case_name(dispute)
    ruling = response_text.strip()
    holding = "Ordered as stated."

    import json as _json, re as _re
    try:
        cleaned = _re.sub(r"^```(?:json)?|```$", "", response_text.strip(), flags=_re.MULTILINE).strip()
        data = _json.loads(cleaned[cleaned.index("{"):cleaned.rindex("}") + 1])
        case_name = str(data.get("name", case_name)).strip()
        ruling = str(data.get("ruling", ruling)).strip()
        holding = str(data.get("holding", holding)).strip()
    except Exception:
        print("(model reply was not valid JSON, showing raw text)")

    if ", Case #" in case_name:
        case_name = case_name.split(", Case #")[0].strip()

    next_id = max([p.get('case_number', 0) for p in precedents], default=0) + 1

    new_case = {
        "case_number": next_id,
        "name": case_name,
        "dispute": dispute,
        "ruling": ruling,
        "holding": holding
    }

    save_precedent(new_case)

    print("=" * 60)
    print(f" COFFEE SHOP COURT — CASE #{next_id}: {case_name}")
    print("=" * 60)
    print(f"DISPUTE: {dispute}\n")
    print(f"RULING:\n{ruling}\n")
    print(f"HOLDING: {holding}")
    print("=" * 60)
    print(f"Saved new precedent to {PRECEDENTS_FILE}.")

if __name__ == "__main__":
    main()
