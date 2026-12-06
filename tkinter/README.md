# Tkinter Desktop Applications

A collection of standalone Python desktop applications built with Tkinter and CustomTkinter, exploring web scraping, external data acquisition, interactive data exploration, and Retrieval-Augmented Generation (RAG).

These projects demonstrate the integration of data processing and AI workflows into graphical desktop interfaces, including browser automation, asynchronous data retrieval, thread-safe GUI updates, and local embedding inference.

[← Back to Portfolio Overview](../README.md)

## Projects & Demonstrations

| Project | Key Capabilities | Source Code | Execution |
| --- | --- | --- | --- |
| **Chickpt Taipei Job Scraper** | Job listing collection, web scraping, desktop GUI | [View Code](./chickpt_taipei_job_scraper/) | Local |
| **CTEE News Explorer** | Selenium automation, news collection, keyword filtering, background threading, CSV export | [View Code](./ctee-selenium-scraper/) | Local |
| **MOPS Announcement Explorer** | Financial announcement retrieval, HTML parsing, thread-safe data processing, filtering, CSV export | [View Code](./mops_tkinter/) | Local |
| **Multi-Strategy RAG Desktop** | Local ONNX embeddings, eight retrieval strategies, Groq LLM integration, document Q&A | [View Code](./rag-tkinter-mac/) | Local |
| **RemoteOK Job Scraper** | Remote job listing exploration, data retrieval, CustomTkinter interface | [View Code](./remoteok_customtkinter/) | Local |

These applications are designed for local desktop execution rather than public web hosting. Refer to each project's README for application previews and execution instructions.

## Technical Highlights

### Desktop Application Development

- Tkinter and CustomTkinter graphical interfaces.
- Interactive data exploration.
- Event-driven application workflows.
- Background worker threads.
- Thread-safe queue communication.
- Responsive GUI updates during network operations.

### Web Scraping & Data Acquisition

- HTTP-based data retrieval.
- HTML parsing using BeautifulSoup.
- Selenium browser automation.
- External job listings, financial news, and corporate announcements.
- Keyword-based data filtering.
- CSV export.

### AI & Document Question Answering

- PDF and DOCX document ingestion.
- Local multilingual ONNX embeddings.
- Eight configurable retrieval strategies.
- Groq LLM integration.
- Document evidence display.
- Conversation history.
- CSV and DOCX export.

## Technologies

| Category | Technologies |
| --- | --- |
| Programming | Python |
| Desktop GUI | Tkinter, CustomTkinter |
| Web Scraping | Requests, BeautifulSoup, Selenium |
| Concurrency | Threading, Queue |
| AI & Embeddings | ONNX Runtime, multilingual MiniLM |
| LLM Integration | Groq API |
| Data Export | CSV, DOCX |
| Version Control | Git, GitHub |

## Repository Structure

```text
tkinter/
├── chickpt_taipei_job_scraper/
├── ctee-selenium-scraper/
├── mops_tkinter/
├── rag-tkinter-mac/
├── remoteok_customtkinter/
└── README.md
```

## Running Locally

Each application maintains its own dependencies and execution instructions.

Verify that Python has working Tkinter support:

```bash
python -m tkinter
```

Create an isolated Python environment from the selected project directory:

```bash
python -m venv .venv
```

Activate the environment on macOS or Linux:

```bash
source .venv/bin/activate
```

On Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install the project dependencies:

```bash
python -m pip install -r requirements.txt
```

Most applications use `app.py` as their entry point:

```bash
python app.py
```

The standalone RAG application uses:

```bash
python app_tk.py
```

Refer to each project's README for additional requirements, including browser installation, API credentials, and model downloads.

## Platform Compatibility

The applications were developed primarily in a macOS environment.

Python, Tkinter, and CustomTkinter support multiple operating systems. However, application compatibility on Windows and Linux has not been formally validated and may require platform-specific adjustments.

## Limitations

- External websites and data sources may change their structure or access policies.
- Web scraping applications must respect the source website's terms and access restrictions.
- Some applications require internet access, browser dependencies, or external API credentials.
- These projects are educational implementations rather than production-ready applications.

## Related Projects

- [Streamlit Applications](../streamlit/)
- [Gradio Applications & Cloud Deployment](../gradio/)
- [RAG, API & Messaging Integrations](../rag-api-messaging-integrations/)

---

**Maintained by [Athie Lee](https://github.com/athenayun)**