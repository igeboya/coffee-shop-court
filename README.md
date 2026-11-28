# Coffee Shop Court ☕⚖️

A petty judicial CLI agent built for the Fly.io Hacksgiving hackathon. Adjudicates micro-disputes between patrons and baristas with absolute judicial severity and deadpan humor, citing binding precedents from `precedents.json`.

Designed to run locally and move to a Fly.io Sprite with zero code changes, utilizing the Sprites connector gateway for API key-less LLM operations.

## Features
- **Precedent Matching**: Searches past rulings using keyword overlap.
- **Deadpan Rulings**: Consults Google Gemini to deliver binding micro-jurisprudence citing specific prior case numbers.
- **Self-Updating**: Automatically appends new rulings to `precedents.json`.
- **Sprite Ready**: All LLM interactions are isolated inside a single `call_llm(prompt)` function ready for gateway routing.

## Usage

1. Set your local Gemini API key:
   ```bash
   export GEMINI_API_KEY="your-api-key"
   ```

2. Run a petty dispute:
   ```bash
   python court.py "The guy next to me is playing TikToks on speaker without headphones while taking up a four-person booth with a single iced americano."
   ```
