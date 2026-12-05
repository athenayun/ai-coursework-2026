# Taiwan Open Data Explorer — Gradio & PWA on Render

A cloud deployment variant of the Taiwan Open Data Explorer, combining a responsive Gradio frontend, FastAPI application serving, and Progressive Web App (PWA) functionality.

The project demonstrates the transition from local Python application development to HTTPS-hosted web services using Render.

## Deployment Status

The application was deployed experimentally on Render.

The service is currently suspended to prioritize available cloud resources for other deployment experiments.

Local execution remains available using the instructions below.

## Features

- Interactive CSV data exploration.
- External data retrieval using Requests.
- Data processing using Pandas.
- Responsive Gradio interface.
- FastAPI application wrapper.
- Uvicorn application serving.
- Same-origin PWA manifest, service worker, icons, and offline fallback.
- Render deployment configuration.

## Technologies

- Python
- Gradio
- FastAPI
- Uvicorn
- Pandas
- Requests
- Progressive Web Apps (PWA)
- Responsive Web Design (RWD)
- Render

## Application Architecture

```text
Browser / Mobile Device
          |
          v
HTTPS Web Service (Render)
          |
          v
Uvicorn + FastAPI
          |
          +-- Gradio Interface
          +-- PWA Manifest
          +-- Service Worker
          +-- Static Assets
          |
          v
Python Data Processing
          |
          v
External CSV Data Source
```

## Project Structure

```text
esg-render-deployment/
├── app.py
├── requirements.txt
├── render.yaml
├── static/
└── README.md
```

## Running Locally

From this project directory:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
uvicorn app:app --host 127.0.0.1 --port 7860
```

Open `http://127.0.0.1:7860` in a browser.

Use browser Developer Tools to inspect responsive layouts, the PWA manifest, and service worker registration.

## Deployment on Render

The application can be deployed as a Python Web Service using the following configuration:

| Setting | Value |
| --- | --- |
| Repository | `athenayun/ai-coursework-2026` |
| Branch | `main` |
| Root Directory | `gradio/esg-render-deployment` |
| Runtime | Python |
| Build Command | `pip install -r requirements.txt` |
| Start Command | `uvicorn app:app --host 0.0.0.0 --port $PORT` |

A `render.yaml` configuration file is included for deployment reference.

When deploying through a Render Blueprint, ensure the Blueprint path and service root directory match the current monorepo structure.

## PWA Verification

After deployment, verify the following endpoints:

- `/manifest.webmanifest`
- `/service-worker.js`
- `/icon-192.png`

Inspect the browser's Application panel to verify manifest loading and service worker registration.

PWA installation requirements and behavior vary across browsers and operating systems.

## Engineering Considerations

- Cloud application serving through FastAPI and Uvicorn.
- Consistent routing for frontend and static PWA resources.
- Environment-specific port configuration.
- HTTPS hosting for PWA functionality.
- Monorepo-based deployment configuration.
- Cloud resource allocation and service lifecycle management.

## Security & Limitations

- The PWA provides an offline fallback page, not offline CSV processing.
- External data providers may restrict requests from cloud-hosted IP addresses.
- Cloud resource limits and service availability depend on the selected hosting plan.
- Public deployments require URL validation, approved-domain allowlists, request limits, rate limiting, and SSRF protection.
- This project is an experimental deployment rather than a production-ready service.

## Related Projects

- [Original ESG Gradio Application](../esg-gradio-app/)
- [ESG Streamlit Dashboard](../../streamlit/esg_streamlit/)

## Navigation

- [Gradio Applications](../README.md)
- [Portfolio Overview](../../README.md)

---

**Maintained by [Athie Lee](https://github.com/athenayun)**