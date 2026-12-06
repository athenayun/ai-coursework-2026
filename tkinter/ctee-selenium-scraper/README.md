# CTEE News Explorer

A CustomTkinter desktop application for collecting financial news from CTEE using a visible local Chrome browser and Selenium.

[Back to Tkinter Applications](../README.md)

## Application Preview

![CTEE News Explorer screenshot](./screenshots/application.png)

*The preview shows 15 retrieved Financial Highlights articles.*

## Features

- Select Financial Highlights or Taiwan Stock Market topics.
- Display publication dates, headlines, summaries and article links.
- Filter articles using comma-separated keywords with Any/All matching.
- Export filtered results as UTF-8-SIG CSV.
- Double-click an article to open it in the browser.
- Retrieve data in a background worker thread and update widgets on the main thread through a queue.

## Technologies

Python 3.10+, CustomTkinter, Selenium, Google Chrome, Selenium Manager, threading and Queue.

## Application Architecture

```text
GUI event → Background worker → Fetch and parse data
                                   ↓
Main GUI thread ← Thread-safe result queue
```

Network operations run outside the GUI thread; widget updates are handled by the main thread.

## Running Locally

Run the following commands from this application’s directory. A Python installation with working Tk support is required. Python 3.10+ is required by the existing setup instructions.

```bash
python3 -m tkinter
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python app.py
```

## Usage

Install Google Chrome before running. Select topics and click **Fetch selected topics**. Optionally enable keyword filtering and apply the filter before exporting. Selenium Manager handles ChromeDriver when possible.

## Platform Compatibility

Local execution has been demonstrated on macOS. Windows and Linux compatibility has not been formally validated; platform-specific dependency or configuration changes may be required.

## Limitations

Financial Highlights retrieval was demonstrated; Taiwan Stock Market retrieval remains unverified. CTEE may change its HTML or restrict automated access. The application does not bypass challenges or CAPTCHAs. Keep requests modest and respect site terms.

This is an educational desktop application, not a hosted web demo or production service.
