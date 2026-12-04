# Taiwan OTC ESG Greenhouse Gas Dashboard

An interactive Streamlit dashboard for exploring greenhouse gas emission disclosures from Taiwan's over-the-counter (OTC) listed companies.

The project demonstrates public data acquisition, data processing, ESG data exploration, and interactive dashboard development.

## Live Demo

[Launch ESG Greenhouse Gas Dashboard](https://ai-coursework-2026-esg.streamlit.app/)

*The application may require a moment to initialize if it has been inactive.*

## Features

- Retrieve official greenhouse gas disclosure data from an external CSV source.
- Filter ESG reporting data by company and year.
- Explore greenhouse gas emission information through interactive charts.
- Export filtered datasets as CSV.
- Preserve records containing incomplete ESG reporting information.

## Technologies

- Python
- Streamlit
- Pandas
- Requests
- Government Open Data

## Data Sources

- [Taiwan Government Open Data — Dataset 156375](https://data.gov.tw/dataset/156375)
- [Official CSV Dataset](https://mopsfin.twse.com.tw/opendata/t187ap46_O_1.csv)

## Data Processing

The application retrieves CSV data using `requests.get()` and processes it with `pandas.read_csv()`.

SSL certificate verification remains enabled during data retrieval.

Missing values are handled without indiscriminately removing incomplete records, since ESG reporting fields may legitimately contain missing information.

## Running Locally

From this project directory:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
streamlit run app.py
```

## Limitations

- Data availability depends on the external data provider.
- ESG reporting completeness may vary between companies and reporting years.
- The dashboard is intended for exploratory analysis rather than formal ESG assessment.

## Navigation

- [Streamlit Applications](../README.md)
- [Portfolio Overview](../../README.md)

---

**Maintained by [Athie Lee](https://github.com/athenayun)**