# Chickpt Taipei Job Scraper

A Python desktop application for collecting and exploring Taipei job listings from Chickpt. Developed as part of Python coursework, it combines paginated web scraping with a graphical results table.

[Back to Tkinter Applications](../README.md)

## Application Preview

![Chickpt Taipei Job Scraper screenshot](./screenshots/application.png)

*The preview shows 60 jobs collected from pages 1–3.*

## Features

- Configure start and end pages for collection.
- Display job titles, hourly wages, work locations, company names, update times and source page numbers.
- Show per-page collection progress and total results.
- Export collected listings to CSV.

## Technologies

Python, Tkinter-based GUI, project-specific scraping dependencies (see `requirements.txt`).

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

Select a page range and click **Start Scraping**. Review the results and use **Export CSV** to save them.

## Platform Compatibility

Local execution has been demonstrated on macOS. Windows and Linux compatibility has not been formally validated; platform-specific dependency or configuration changes may be required.

## Limitations

Website structure, data availability and access restrictions may change. Respect the source website’s terms and access policies.

This is an educational desktop application, not a hosted web demo or production service.
