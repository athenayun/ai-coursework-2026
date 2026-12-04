# E-commerce Price Comparison | PChome × MOMO 商品價格比較

An interactive Streamlit application that retrieves and compares keyword-based product pricing data from PChome and MOMO.

The project demonstrates external API integration, data processing, comparative analysis, and interactive data visualization.

## Live Demo

[Launch E-commerce Price Comparison](https://ai-coursework-2026-ecommerce-price-comparison.streamlit.app/)

*The application may require a moment to initialize if it has been inactive.*

## Features

- Keyword-based product search across PChome and MOMO.
- Configurable data retrieval from 1–20 pages per platform.
- Interactive product data tables.
- Platform-specific price summary statistics.
- Line, pie, sunburst, and grouped bar charts.
- CSV export for further analysis.

## Technologies

- Python
- Streamlit
- Plotly
- PChome and MOMO search APIs

## Running Locally

From this project directory:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
streamlit run app.py
```

Enter a product keyword and the number of pages to retrieve per platform, then select **開始擷取與比較** to begin the analysis.

## Limitations

- Third-party search endpoints may change, impose rate limits, or restrict automated requests.
- Platforms may return different products, variants, promotions, and sorting results.
- Comparisons are descriptive rather than matched-SKU price comparisons.
- Plotly uses browser fonts to display Chinese labels without requiring additional font installation.

## Navigation

- [Streamlit Applications](../README.md)
- [Portfolio Overview](../../README.md)

---

**Maintained by [Athie Lee](https://github.com/athenayun)**