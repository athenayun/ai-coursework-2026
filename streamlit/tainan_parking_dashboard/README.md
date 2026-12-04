# Tainan Public Parking Dashboard | 臺南市公有收費停車場

A bilingual Streamlit dashboard for exploring public parking data provided by the Tainan City Government Transportation Bureau.

The project demonstrates government open data integration, exploratory data analysis, interactive filtering, and dashboard development.

## Live Demo

[Launch Tainan Public Parking Dashboard](https://ai-coursework-2026-tainan-parking-dashboard.streamlit.app/)

*The application may require a moment to initialize if it has been inactive.*

## Features

- Retrieve public parking data from an external CSV source.
- Interactive search and filtering through the sidebar.
- Parking capacity summary statistics.
- Bar, pie, and sunburst charts.
- Parking data ranking and exploration.
- Interactive column explorer.
- CSV export for further analysis.
- Bilingual application interface.

## Technologies

- Python
- Streamlit
- Requests
- Government Open Data

## Data Source

[Taiwan Government Open Data — Dataset 102773](https://data.gov.tw/dataset/102773)

**Data provider:** Tainan City Government Transportation Bureau.

The application retrieves CSV data using `requests.get()`. The default download URL is obtained from the official government dataset page.

If the provider changes the CSV download URL, users can enter the updated URL directly in the application's sidebar.

## Running Locally

From this project directory:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
streamlit run app.py
```

## Limitations

- Data availability depends on the government data provider.
- Dataset structures and download URLs may change.
- The dashboard provides exploratory analysis of the available dataset rather than real-time parking availability.

## Navigation

- [Streamlit Applications](../README.md)
- [Portfolio Overview](../../README.md)

---

**Maintained by [Athie Lee](https://github.com/athenayun)**