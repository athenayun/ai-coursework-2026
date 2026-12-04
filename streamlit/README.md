# Streamlit Applications

A collection of interactive Python web applications developed as part of my AI and Python coursework, focusing on web scraping, data processing, exploratory data analysis, and interactive dashboard development.

Each application is independently organized and deployed to demonstrate practical Python development and web-based data applications.

[← Back to Portfolio Overview](../README.md)

## Applications & Live Demos

| Project | Description | Source Code | Live Demo |
| --- | --- | --- | --- |
| **E-commerce Price Comparison** | Compare product pricing information across e-commerce platforms through an interactive web interface. | [View Code](./ecommerce-price-comparison/) | [Launch App](https://ai-coursework-2026-ecommerce-price-comparison.streamlit.app/) |
| **Momo Price Analyzer** | Retrieve and explore product pricing information from Momo through an interactive analysis interface. | [View Code](./momo-price-analyzer/) | [Launch App](https://ai-coursework-2026-momo-price-analyzer.streamlit.app/) |
| **PChome Price Analyzer** | Explore and analyze product pricing data from PChome through a Streamlit application. | [View Code](./pchome-price-analyzer/) | [Launch App](https://ai-coursework-2026-pchome-price-analyzer.streamlit.app/) |
| **Tainan Parking Dashboard** | Explore and visualize parking-related data in Tainan, Taiwan, through an interactive dashboard. | [View Code](./tainan_parking_dashboard/) | [Launch App](https://ai-coursework-2026-tainan-parking-dashboard.streamlit.app/) |
| **Taiwan OTC ESG Greenhouse Gas Dashboard** | Explore company-level greenhouse gas emission disclosures using Taiwan's government open data, with interactive filtering, visualization, and CSV export. | [View Code](./esg_streamlit/) | [Launch App](https://ai-coursework-2026-esg.streamlit.app/) |

> **Live demo note:** Applications hosted on Streamlit Community Cloud may enter sleep mode after periods of inactivity. If prompted, select the option to wake the application and allow a moment for it to initialize.

## Technical Skills Demonstrated

- **Programming:** Python
- **Web Application Development:** Streamlit
- **Data Acquisition:** Web scraping and external data sources
- **Data Processing:** Pandas and project-specific libraries
- **Data Analysis:** Exploratory data analysis and data transformation
- **Data Visualization:** Interactive charts and dashboards
- **Deployment:** Streamlit Community Cloud
- **Version Control:** Git and GitHub

## Repository Structure

```text
streamlit/
├── ecommerce-price-comparison/
├── esg_streamlit/
├── momo-price-analyzer/
├── pchome-price-analyzer/
├── tainan_parking_dashboard/
└── README.md
```

Each application is maintained in its own directory, allowing its source code, dependencies, and deployment configuration to be managed independently.

## Running Locally

### 1. Clone the repository

```bash
git clone https://github.com/athenayun/ai-coursework-2026.git
cd ai-coursework-2026
```

### 2. Create a virtual environment

```bash
python -m venv .venv
source .venv/bin/activate
```

### 3. Install application dependencies

For example, to run the PChome Price Analyzer:

```bash
python -m pip install -r streamlit/pchome-price-analyzer/requirements.txt
```

### 4. Launch the application

From the repository root:

```bash
streamlit run streamlit/pchome-price-analyzer/app.py
```

To run another application, replace the directory path with the corresponding project directory and install its required dependencies.

## Deployment

The applications are deployed independently on [Streamlit Community Cloud](https://streamlit.io/cloud) while sharing a common GitHub repository.

Each deployment references its own application entry point and dependency configuration.

## Notes

- These applications were developed for educational and experimental purposes.
- Applications relying on external websites or APIs may require updates when their data sources change.
- Live demos may experience temporary delays due to cloud resource initialization or external service availability.
- Each project is maintained independently to support future improvements and experimentation.

## Related Projects

For applications involving retrieval-augmented generation (RAG), LLMs, APIs, and messaging integrations, see [RAG, API & Messaging Integrations](../rag-api-messaging-integrations/).

---

**Maintained by [Athie Lee](https://github.com/athenayun)**