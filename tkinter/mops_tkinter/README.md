# MOPS Announcement Explorer

A desktop application for retrieving and exploring material corporate announcements from Taiwan’s Market Observation Post System (MOPS).

[Back to Tkinter Applications](../README.md)

## Application Preview

![MOPS Announcement Explorer screenshot](./screenshots/application.png)

*The preview shows six announcements retrieved in 0.2 seconds in one local run.*

## Features

- Retrieve announcements using HTTP requests and BeautifulSoup parsing.
- Display company codes, names, announcement dates, times and subjects.
- Filter by company code, company name or subject keywords.
- Export visible results as CSV.
- Open linked announcements by double-clicking a row when a link is available.
- Report retrieval duration and errors.

## Technologies

Python, Tkinter-based GUI, Requests, BeautifulSoup, threading and Queue.

## Application Architecture

```text
GUI event → Background worker → Fetch and parse data
                                   ↓
Main GUI thread ← Thread-safe result queue
```

Network operations run outside the GUI thread; widget updates are handled by the main thread.

## Running Locally

Run the following commands from this application’s directory. A Python installation with working Tk support is required.

```bash
python3 -m tkinter
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python app.py
```

## Usage

Click **Fetch / Refresh**, optionally enable keyword filtering, and export the visible results using **Export CSV**.

## Platform Compatibility

Local execution has been demonstrated on macOS. Windows and Linux compatibility has not been formally validated; platform-specific dependency or configuration changes may be required.

## Limitations

Availability depends on the MOPS website and its HTML structure. Announcement links may be unavailable. Respect the source website’s access policies.

This is an educational desktop application, not a hosted web demo or production service.
