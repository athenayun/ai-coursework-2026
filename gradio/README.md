# Gradio Applications & Cloud Deployment

A collection of Python web applications and cloud deployment experiments using Gradio, focusing on interactive data exploration, responsive web interfaces, Progressive Web Apps (PWA), and Retrieval-Augmented Generation (RAG).

These projects explore the transition from local application development to cloud-hosted services, including API integration, containerization, dependency management, and resource-constrained AI inference.

[← Back to Portfolio Overview](../README.md)

## Projects & Deployment Status

| Project | Key Capabilities | Source Code | Status |
| --- | --- | --- | --- |
| **ESG Gradio Application** | Interactive CSV exploration, data processing, responsive UI, PWA shell | [View Code](./esg-gradio-app/) | Local / Colab |
| **ESG Render Deployment** | Gradio, FastAPI, Uvicorn, PWA, HTTPS hosting | [View Code](./esg-render-deployment/) | Deployment suspended |
| **Multi-Strategy RAG — Gradio** | ONNX embeddings, eight retrieval strategies, Groq, Docker, memory-constrained inference | [View Code](./rag-gradio-render-app/) | Experimental deployment |

## Technical Highlights

### Web Application Development

- Interactive Gradio interfaces.
- Responsive web design (RWD).
- FastAPI integration and Uvicorn application serving.
- Progressive Web App (PWA) manifest and service worker.
- Same-origin static assets and offline fallback pages.

### Data Processing

- External CSV data acquisition.
- Data processing using Pandas.
- Missing-value handling.
- Keyword-based filtering.
- Interactive data previews and CSV downloads.

### AI & Retrieval-Augmented Generation

- PDF and DOCX document ingestion.
- Local multilingual embeddings using ONNX Runtime.
- Eight configurable retrieval strategies.
- In-memory cosine similarity vector index.
- Groq LLM integration.
- Interactive conversation history and document exports.

### Cloud Deployment & Engineering

- Python-based web service deployment.
- Docker-based AI application deployment.
- Render service configuration.
- Build-time embedding model downloads.
- Lazy model initialization.
- Dependency compatibility troubleshooting.
- Memory-constrained inference experimentation.

## Technologies

| Category | Technologies |
| --- | --- |
| Programming | Python |
| Web Interface | Gradio |
| Backend | FastAPI, Uvicorn |
| Data Processing | Pandas, Requests |
| Web Technologies | PWA, Responsive Web Design, Service Workers |
| AI & Embeddings | ONNX Runtime, multilingual SentenceTransformer |
| LLM Integration | Groq API |
| Containerization | Docker |
| Cloud Deployment | Render |
| Version Control | Git, GitHub |

## Repository Structure

```text
gradio/
├── esg-gradio-app/
├── esg-render-deployment/
├── rag-gradio-render-app/
└── README.md
```

The ESG Render deployment extends the original ESG Gradio application with cloud-specific configuration and hosting support.

The RAG Gradio application explores deploying a document question-answering pipeline within limited cloud computing resources.

## Deployment Experiments

The applications were developed and deployed experimentally using Render.

The ESG service is currently suspended. The RAG service reached the deployed state, but reliable end-to-end document indexing and inference within the free-tier resource limits have not been validated.

These projects document practical deployment challenges rather than production-ready hosted services.

## Running Locally

Each application maintains its own dependencies and execution instructions.

Refer to the individual project README for environment setup, application entry points, and deployment configuration.

## Related Projects & Live Demos

The following are separate Streamlit implementations available within this repository.

| Related Application | Source Code | Live Demo |
| --- | --- | --- |
| Taiwan OTC ESG Greenhouse Gas Dashboard | [View Code](../streamlit/esg_streamlit/) | [Launch App](https://ai-coursework-2026-esg.streamlit.app/) |
| Multi-Strategy RAG + LINE Broadcast | [View Code](../rag-api-messaging-integrations/rag-streamlit-line/) | [Launch App](https://ai-coursework-2026-rag-linebroadcast.streamlit.app/) |

Explore additional projects:

- [Streamlit Applications](../streamlit/)
- [RAG, API & Messaging Integrations](../rag-api-messaging-integrations/)
- [Tkinter Applications](../tkinter/)

---

**Maintained by [Athie Lee](https://github.com/athenayun)**