# RemoteOK Job Explorer

A CustomTkinter desktop application for retrieving and exploring remote job listings from Remote OK, with configurable search filters and a detailed listing view.

[Back to Tkinter Applications](../README.md)

## Application Preview

![RemoteOK Job Explorer screenshot](./screenshots/application.png)

*The preview shows one matching listing out of 99 retrieved jobs.*

## Features

- Refresh remote job listings.
- Filter by title keywords, location, skills/tags and minimum listed salary in USD.
- Optionally include jobs without listed salaries.
- Display job title, company, location, salary and posting date.
- Inspect selected job descriptions and open original listings.
- Export filtered results to CSV.

## Technologies

Python, CustomTkinter, project-specific data retrieval dependencies (see `requirements.txt`).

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

Click **Refresh Jobs**, enter optional filters and click **Apply Filters**. Select a listing to inspect its details, open the original posting or export filtered results.

## Platform Compatibility

Local execution has been demonstrated on macOS. Windows and Linux compatibility has not been formally validated; platform-specific dependency or configuration changes may be required.

## Limitations

Data availability and fields depend on Remote OK. Remote listings may have geographic restrictions. Some descriptions may contain character-encoding artifacts. Respect the source website’s terms and access policies.

This is an educational desktop application, not a hosted web demo or production service.
