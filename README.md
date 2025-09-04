KDP Public‑Domain Annotated Builder + Telegram Deals Bot

What this repo does
- KDP builder: pulls public‑domain books from Project Gutenberg, adds >20% value (foreword, footnotes, glossary, timeline), and outputs a compliant EPUB + cover + short bullets for KDP.
- Deals bot: posts Epic free games and GOG deals to your Telegram channel, rewriting GOG links via your affiliate redirect.

Quick start (you do)
1) Create a new GitHub repo and push these files.
2) For KDP builder: trigger workflow “build-kdp-ebooks”, then download the EPUB artifact and upload to KDP. Keep “(Annotated)” in the title and paste the 4 bullets from the metadata JSON.
3) For deals bot: add three GitHub secrets (TELEGRAM_BOT_TOKEN, TELEGRAM_CHANNEL, AFFILIATE_REDIRECT_BASE), then trigger “deals-bot”.

Files to edit later
- books.yml — change Gutenberg IDs to the titles you want.
- bot secrets — update in GitHub repo settings → Secrets and variables → Actions.

Notes
- Model fallback: the builder will try microsoft/phi-3-mini-4k-instruct, then TinyLlama; if both fail, it emits a simple stub so workflow still completes. You can set MODEL_NAME env var in the workflow to force a model.
- Covers are 1600×2560 PNG (KDP-appropriate aspect, portrait).
- Outputs land in output/ (EPUBs as artifacts; covers + metadata committed to repo).

