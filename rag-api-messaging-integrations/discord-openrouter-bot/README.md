# Discord OpenRouter Bot

A CustomTkinter desktop controller for a Discord chatbot powered by OpenRouter.

[← Back to integrations](../README.md)

## Features

- Masked credentials with show/hide controls and OpenRouter key validation (reported key usage, not model access).
- Editable model ID, customizable system prompt and 0–20 recent AI conversation turns per channel.
- All messages, @Mention (default, including DMs), and command prefix (`!ask`) modes.
- Local `hello` greeting after trigger filtering; other eligible messages use the LLM.
- Timestamped, color-coded logs, reply latency, server count, clear log, light/dark appearance and start/stop controls.
- Background asyncio worker, asynchronous HTTP requests and thread-safe GUI event queue.

## Requirements and installation

Python 3.10+ with Tk support, internet access, Discord bot token and OpenRouter API key.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python app.py
```

On Windows use `.venv\Scripts\activate` instead. On macOS, check Tk with `python -m tkinter` if necessary.

## Configuration

1. In the [Discord Developer Portal](https://discord.com/developers/applications), enable Bot > Privileged Gateway Intents > Message Content Intent.
2. Install the bot into a private test server with View Channels and Send Messages permissions.
3. Enter your bot token and OpenRouter API key. Test the key if desired.
4. Keep `openrouter/free` for free routing, subject to availability and rate limits. Other models may incur costs.
5. Choose a system prompt, memory length and trigger mode. Click Start bot and wait for Online.
6. Mention the bot with `hello`, then mention it with a question. In prefix mode use `!ask hello` or `!ask <question>`; in all-message mode use plain text.
7. Stop the bot before changing settings. Keep the app running to receive replies.

## Privacy and behavior

Use a private test server. Eligible AI messages and recent AI history are sent to OpenRouter. Memory is shared within each channel, is not persisted, and resets on restart. Set memory to zero to disable history. Credentials are masked by default and not saved; they remain in process memory during use. Never commit credentials. Logs omit message contents and raw API errors. Long responses are split and generated mentions are disabled.

## Troubleshooting

- HTTP 401: check the API key.
- HTTP 402: select a free model or check credits.
- HTTP 429: wait for rate limits to reset.
- Discord connection failure: check token, intents, permissions and network.
- A successful key check does not guarantee model availability or sufficient credits.

## Demonstrations

The following screenshots, if retained from version 1, demonstrate the original interface and conversation. Replace them with version 2 screenshots after local testing.

![Original desktop interface](screenshots/app_demo.png)

![Discord conversation](screenshots/discord_demo.png)

## Testing status

Version 1 was demonstrated locally. Version 2 has passed Python syntax validation; live API integration and GUI rendering still require local testing.
