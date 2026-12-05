# Taiwan Open Data Explorer — Gradio, RWD & PWA

An interactive Python web application for exploring CSV-based open datasets through a responsive Gradio interface.

The project demonstrates external data acquisition, data processing, interactive filtering, responsive web development, and Progressive Web App (PWA) integration.

## Demonstration

This application is designed for local execution and Google Colab experimentation.

A cloud deployment variant is available in [ESG Render Deployment](../esg-render-deployment/).

## Features

### Data Exploration

- Retrieve CSV datasets from configurable external URLs.
- Process datasets using Pandas.
- Handle missing values.
- Filter records using keywords.
- Preview processed data interactively.
- Download CSV results.

### Web Application

- Interactive Gradio interface.
- Responsive web design (RWD).
- FastAPI application wrapper.
- Progressive Web App manifest.
- Service worker and offline fallback page.
- Same-origin static assets and application icons.

## Technologies

- Python
- Gradio
- Pandas
- Requests
- FastAPI
- Uvicorn
- Progressive Web Apps (PWA)
- Responsive Web Design (RWD)

## Application Architecture

```text
External CSV Source
        |
        v
HTTP Data Retrieval
        |
        v
Pandas Data Processing
        |
        v
Missing-Value Handling & Filtering
        |
        v
Gradio Interface
        |
        +-- Data Preview
        +-- CSV Download

FastAPI
        |
        +-- Gradio Interface
        +-- PWA Manifest
        +-- Service Worker
        +-- Static Assets
        +-- Offline Fallback
```

## Running Locally

From this project directory:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python app.py
```

## Running in Google Colab

```python
!pip -q install -r requirements.txt
!python app.py
```

Alternatively, load `app.py` into Colab and launch the Gradio interface after installing the dependencies.

Colab's embedded iframe and proxy environment are not reliable origins for testing installable PWA functionality.

## PWA Testing

Start the FastAPI application locally:

```bash
uvicorn app:app --host 127.0.0.1 --port 7860
```

Open `http://127.0.0.1:7860` in a browser.

Use browser Developer Tools to inspect:

- Responsive layouts.
- Application manifest.
- Service worker registration.
- Application icons.
- Offline fallback behavior.

For remote PWA hosting, an HTTPS origin is required. Installation behavior varies across browsers and operating systems.

## Offline Behavior

The service worker caches static icons and the offline fallback page.

CSV retrieval, external data requests, and Gradio processing require an active network connection.

This application implements a PWA shell rather than a fully offline data exploration system.

## Security & Limitations

- External CSV sources may change or become unavailable.
- PWA installation support varies by browser.
- Configurable URLs trigger server-side HTTP requests.
- Public deployments require approved-domain allowlists, request limits, rate limiting, and protection against server-side request forgery (SSRF).
- The application is intended for educational and trusted local use.

## Related Projects

- [ESG Render Deployment](../esg-render-deployment/)
- [ESG Streamlit Dashboard](../../streamlit/esg_streamlit/)

## Navigation

- [Gradio Applications](../README.md)
- [Portfolio Overview](../../README.md)

---

**Maintained by [Athie Lee](https://github.com/athenayun)**