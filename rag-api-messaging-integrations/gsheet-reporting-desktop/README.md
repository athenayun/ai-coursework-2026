# Google Sheets Multi-Channel Reporting Desktop

A Python desktop application for retrieving, filtering, analyzing, and distributing structured data from publicly accessible Google Sheets.

The project demonstrates data processing, configurable report generation, desktop application development, and external messaging API integration.

**Current version:** V6

## Demonstration

This application is designed to run locally. Follow the setup instructions below.

## Features

### Data Acquisition & Processing

- Retrieve data from publicly accessible Google Sheets URLs.
- Dynamic column selection.
- Keyword filtering across columns.
- Configurable query results from 1–100 rows.
- Query timestamp, filtering duration, and sheet loading duration tracking.

### Report Generation

- Consistent query snapshots for reporting and export.
- CSV, Excel, Word, and TXT export.
- Configurable report titles and introductory notes.
- Message previews before delivery.
- Formula injection protection for CSV and Excel exports.

### Multi-Channel Delivery

| Channel | Capabilities |
| --- | --- |
| Telegram | Formatted tables, paginated messages, customizable report titles |
| LINE | Push and Broadcast messaging, formatted record lists |
| Email | Resend API integration, customizable subjects and bodies, CSV and Word attachments |

## Application Workflow

```text
Google Sheets
      |
      v
Data Retrieval
      |
      v
Column Selection & Filtering
      |
      v
Saved Query Snapshot
      |
      +-- CSV / Excel / Word / TXT
      |
      +-- LINE / Telegram / Email
```

## Technologies

- Python 3.10+
- Tkinter
- Pandas
- Google Sheets
- LINE Messaging API
- Telegram Bot API
- Resend API

No LLM or GPU is required.

## Running Locally

From this project directory, using a Python environment with Tk support:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python app.py
```

## Usage

1. Enter a publicly accessible Google Sheets URL.
2. Load the worksheet.
3. Select the required columns.
4. Apply optional keyword filters.
5. Configure the number of result rows and run the query.
6. Export the results or select a messaging channel.
7. Configure delivery credentials and destination.
8. Preview and confirm the report before sending.

## API Configuration

### Telegram

- Bot token
- Numeric chat ID

Start the bot before sending messages. Long tables are split into pages, and long cell values may be shortened.

### LINE

- Channel access token
- Recipient user, group, or room ID for Push messaging

Push is the default delivery method. Broadcast sends to all eligible followers and may consume message quota.

### Resend

- API key
- Sender email
- Recipient email

The default `onboarding@resend.dev` testing sender generally supports delivery only to the account owner's email address. Verify a sender domain for general delivery.

## Security & Limitations

- Private Google Sheets authentication is not implemented.
- Credentials are not persisted by the application.
- Delivery requires explicit confirmation.
- API acceptance does not guarantee successful delivery.
- Partial delivery may occur; verify results before retrying.
- The latest GUI and live API integrations require local testing.

## Navigation

- [RAG, API & Messaging Integrations](../README.md)
- [Portfolio Overview](../../README.md)

---

**Maintained by [Athie Lee](https://github.com/athenayun)**