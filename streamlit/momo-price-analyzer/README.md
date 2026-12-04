# MOMO Product Price Analyzer

An interactive Streamlit application for retrieving, exploring, and analyzing product pricing information from the MOMO shopping platform.

The project demonstrates automated data acquisition, exploratory data analysis, and interactive visualization.

## Live Demo

[Launch MOMO Price Analyzer](https://ai-coursework-2026-momo-price-analyzer.streamlit.app/)

*The application may require a moment to initialize if it has been inactive.*

## Features

- Keyword-based product search.
- Configurable number of pages for data retrieval.
- Interactive product data tables.
- Average, minimum, and maximum price statistics.
- Line, pie, and sunburst charts.
- CSV export for further analysis.

## Technologies

- Python
- Streamlit
- Plotly
- MOMO search API

## Running Locally

From this project directory:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
streamlit run app.py
```

Enter a product keyword and the number of pages to retrieve, then explore the resulting product data and price visualizations.

## Limitations

- MOMO's search API may change or restrict automated requests.
- Successful data retrieval depends on external service availability.
- Plotly uses browser fonts to display Chinese labels without additional font installation.

## Navigation

- [Streamlit Applications](../README.md)
- [Portfolio Overview](../../README.md)

---

**Maintained by [Athie Lee](https://github.com/athenayun)**