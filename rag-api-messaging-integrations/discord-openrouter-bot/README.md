# Discord OpenRouter Bot

A CustomTkinter desktop controller combining a basic Discord greeting bot with an OpenRouter chatbot.

[← Back to RAG, API & Messaging Integrations](../README.md)

## Features

- CustomTkinter desktop interface with masked credential inputs, connection status, and activity logs.
- Start and stop controls for the Discord bot.
- Local `hello` greeting and AI-generated replies through OpenRouter.
- Configurable model with `openrouter/free` as the default.
- Background asynchronous execution to keep the GUI responsive.

## Demonstrations

### Desktop interface

![Desktop interface connected to Discord](screenshots/app_demo.png)

### Discord conversation

![Discord bot responding to a user message](screenshots/discord_demo.png)

Identifying names are redacted in the screenshots.

## Requirements
Python 3.10+ with Tk support, internet access, a Discord bot token, and an OpenRouter API key.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python app.py
```

On Windows activate with `.venv\Scripts\activate` instead. On macOS, check Tk with `python -m tkinter` if the GUI fails to open.

## Discord setup
1. In the Discord Developer Portal, open your application and enable **Bot > Privileged Gateway Intents > Message Content Intent**.
2. Install the bot into your private test server with View Channels and Send Messages permissions.
3. Enter the bot token and OpenRouter API key in the app. Leave the model as `openrouter/free` to use free routing, subject to availability and rate limits.
4. Click Start bot. Wait for Online. Send `hello` to test the local greeting, then another text message to test AI.
5. Click Stop bot when finished. The app must remain running for the bot to respond.

## Privacy and behavior
The bot replies to non-bot text messages it receives, not just mentions. Use a private test server: non-greeting messages are sent to OpenRouter. No conversation history is maintained. Credentials are masked and not saved by the app; they remain in process memory while in use. Never commit real credentials. Long replies are split to fit Discord message limits. The app logs events rather than message content or raw API errors.

## Troubleshooting
- 401: check OpenRouter key.
- 402: use a free model or check account credits.
- 429: wait for rate limits to reset.
- Discord connection failure: check bot token, Message Content Intent and network.

Local GUI startup, Discord connection, and an AI-generated reply using `openrouter/free` have been demonstrated. Other models, error paths, and cross-platform behavior have not been comprehensively tested.
