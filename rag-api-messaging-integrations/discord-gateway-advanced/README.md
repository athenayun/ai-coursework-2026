# Advanced Discord AI Gateway

Multi-page CustomTkinter control console adapted from the course reference `discord_ai_gateway.py`. Uses discord.py and OpenRouter, not OpenClaw or ChatGPT.

## Run

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python app.py
```

Enable Message Content Intent in the Discord Developer Portal, invite the bot to a private server, and stop other instances. Enter credentials in Channels and Models, select `openrouter/free`, and start the gateway. Local Chat can use OpenRouter without connecting Discord.

## Features

- Local chat, overview dashboard, channels, models, sessions, settings, logs and help.
- PDF and text attachments, web search, webpage Q&A, per-channel memory.
- Configurable limits and long replies split into messages or attached Markdown.
- `!help`, `!status`, `!search query`, `!url URL`, `!doc`, `!cleardoc`, `!clearurl`, `!clear`, `!setrole`, `!role`, `!resetrole`.

## Security and limitations

Credentials are never saved by the configuration writer or loaded from disk. Non-secret settings are stored in `~/.discord_gateway_advanced/config.json`. Known credential values are redacted from GUI logs. Use private channels: channel context is shared and submitted to OpenRouter. Search queries go to DDGS. Public URL checks and disabled redirects reduce network risks but do not eliminate DNS rebinding. No OCR or vector retrieval. Model availability and fees depend on OpenRouter. English interface and built-in messages.

## Demonstrations

### Gateway overview
![Gateway overview](screenshots/gateway_overview.png)

### Local conversation memory
![Local chat memory](screenshots/local_chat_memory.png)

### Local PDF Q&A
![Local PDF Q&A](screenshots/local_pdf_qa.png)

### Discord web search and webpage Q&A
![Search command](screenshots/discord_web_search.png)

![Webpage Q&A](screenshots/discord_webpage_qa.png)

## Project status

Version 3.1 has been demonstrated locally on macOS: English GUI, local chat and short-term memory, PDF Q&A, Discord mentions and commands, webpage extraction and Q&A, and basic chat scrolling. Search-command responses were observed, but source accuracy and session isolation have not been independently verified. The local chat is not confirmed to execute web commands.

Known limitations: intermittent model timeouts and truncated or empty responses, rough scrolling, non-selectable chat text, non-clickable local links, incomplete Markdown rendering and no persistent chat history. This is an educational application, not a production service. Screenshots have been anonymized.
