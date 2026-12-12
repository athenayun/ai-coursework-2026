# Discord OpenRouter Bot

CustomTkinter controller for Discord and OpenRouter with PDF Q&A, web search and webpage Q&A.

## Run

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python app.py
```

On Windows activate with `.venv\Scripts\activate`. Tk must be installed in your Python distribution.
Enable Message Content Intent in the Discord Developer Portal and invite your bot with View Channel, Send Messages, and Read Message History permissions. Use a private test server. Stop other instances of the same bot first.
Enter both credentials in the GUI, select a model available to your OpenRouter account, and start the bot. Credentials are not saved. All messages mode responds to eligible messages; Mention mode requires a mention in servers; Command prefix mode accepts prefixed commands or `! your question`.

## Tests (default prefix !, All messages mode)

- `!help`, `!setrole You are an ML tutor`, `!role`, `!resetrole`
- Upload a text-based PDF, then ask for a summary; `!pdf`, `!clearpdf`.
- `!search Explain PyTorch MPS and cite sources`.
- `!url https://example.com`, then ask what the page says; `!clearurl`.
- Ask for a long explanation to test message splitting.
- `!reset` clears conversation history; stop and restart to clear all in-memory state.

## Limitations and privacy

Context is shared per Discord channel, not per user. Eligible messages, PDF excerpts and webpage excerpts are sent to OpenRouter; search queries go to DDGS. No OCR, vector database, persistent history, JavaScript rendering or webpage redirects. PDF extraction is limited to 300 pages and configured characters. Long replies are split conservatively; Markdown fences may span messages. Search results may be inaccurate. Model usage may incur charges. Use trusted files and private channels. The integrated application has been run locally; individual feature regression tests are recommended.

## Demonstrations

### Desktop controller
![Connected desktop controller](screenshots/app_demo.png)

### Discord PDF Q&A
![PDF Q&A](screenshots/discord_pdf_qa.png)

### Discord web search
![Web search](screenshots/discord_web_search.png)

## Project status

Locally demonstrated on macOS: GUI, Discord connection, PDF Q&A and search-command responses. Search citations and factual accuracy have not been independently verified. This is an educational application, not a production service. Screenshots have been anonymized.
