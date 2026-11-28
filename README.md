# Coffee Shop Court ☕⚖️

A tiny agent that rules on petty coffee shop disputes and cites its own past rulings as binding precedent. Built for the Fly.io Hacksgiving hackathon.

It runs on a Fly.io Sprite and talks to Gemini through the Sprites Gemini connector, so there is no API key on the machine.

## What it does

1. You type a dispute: "Someone left their laptop on a table for an hour."
2. The agent searches `precedents.json` for the most similar past cases (keyword overlap, no vector database).
3. Gemini writes a short, deadpan ruling that must cite earlier cases in the form `Per <name>, Case #<number>`.
4. The new ruling is saved with the next case number, so it becomes precedent for the next dispute.

Rulings build on each other. Case #11 can cite case #10, which was created minutes earlier by the same agent.

## Run it on a Sprite

```
git clone https://github.com/igeboya/coffee-shop-court
cd coffee-shop-court
export GATEWAY_URL="https://api.sprites.dev/v1/gateway/gemini/<your-connector-id>"
python3 court.py "Someone sat at the laptop table without ordering anything"
```

`GATEWAY_URL` comes from the Gemini connector page in the Fly.io dashboard. The Sprite name must match the connector's access policy. No API key is stored on the Sprite.

## Run it locally (for testing)

```
export GEMINI_API_KEY="your-api-key"
python3 court.py "A customer kept their laptop at the table after the cafe asked for the seat back"
```

If `GATEWAY_URL` is set, the agent uses the connector. Otherwise it uses `GEMINI_API_KEY`.

## Files

- `court.py`: the whole agent, standard library only (Python 3).
- `precedents.json`: eight seed rulings. New rulings are appended here.

## Notes

- All model calls go through one function, `call_llm`, with retries on HTTP 429 and 503.
- Model: `gemini-3.5-flash-lite`.
- Precedent matching is deliberately simple. A weak match can lead to a loosely related citation, which is part of the humor.
