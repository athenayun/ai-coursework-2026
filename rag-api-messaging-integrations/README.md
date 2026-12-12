# RAG, API & Messaging Integrations

A collection of Python applications exploring Retrieval-Augmented Generation (RAG), large language model integration, document question answering, structured data processing, and automated multi-channel reporting.

These projects demonstrate the integration of local ONNX embedding models, configurable retrieval strategies, Groq and OpenRouter LLM inference, and external APIs into interactive web and desktop applications.

Supported integrations include Google Sheets, LINE Messaging API, Telegram Bot API, Discord Bot API, and Resend Email API, enabling configurable information retrieval, report generation, interactive chatbot responses, and multi-channel delivery.

[← Back to Portfolio Overview](../README.md)

## Projects & Demonstrations

| Project | Key Capabilities | Source Code | Demo |
| --- | --- | --- | --- |
| **Multi-Strategy RAG — Streamlit** | Document Q&A, multilingual ONNX embeddings, eight retrieval strategies, Groq LLM integration, LINE Broadcast | [View Code](./rag-streamlit-line/) | [Launch App](https://ai-coursework-2026-rag-linebroadcast.streamlit.app/) |
| **Multi-Strategy RAG — Desktop** | Local document indexing, multi-strategy retrieval, LLM answer generation, LINE Broadcast | [View Code](./rag-tk-line-broadcast/) | Local application |
| **RAG Reporting Desktop** | Multi-strategy RAG, evidence retrieval, AI-generated reports, LINE, Telegram, and Resend email integration | [View Code](./rag-reporting-desktop/) | Local application |
| **Google Sheets Reporting Desktop** | Google Sheets data acquisition, filtering, structured report generation, LINE, Telegram, and Resend email integration | [View Code](./gsheet-reporting-desktop/) | Local application |
| **Discord OpenRouter Bot** | Discord chatbot, PDF Q&A, web search, webpage Q&A, CustomTkinter controller | [View Code](./discord-openrouter-bot/) | [Screenshots](./discord-openrouter-bot/#demonstrations) |
| **Advanced Discord AI Gateway** | Multi-page console, local AI chat, document Q&A, Discord sessions and usage monitoring | [View Code](./discord-gateway-advanced/) | [Screenshots](./discord-gateway-advanced/#demonstrations) |

> The Streamlit demonstration may require a moment to initialize after periods of inactivity. Desktop applications can be run locally using the instructions in their respective project READMEs.

## Technical Highlights

### Retrieval-Augmented Generation

- PDF and DOCX document ingestion.
- Local multilingual embeddings using ONNX Runtime.
- Eight retrieval strategies: semantic, TF-IDF, hybrid, reranking, multi-query, compression, parent-child, and HyDE.
- LLM-based answer generation through Groq.
- Retrieved evidence and conversation history.
- Retrieval and generation duration tracking in the RAG Reporting Desktop application.

### Data Processing & Reporting

- Google Sheets data acquisition.
- Dynamic column selection and keyword filtering.
- Query snapshots and execution duration tracking.
- CSV, Excel, Word, and TXT exports, depending on the application.
- Configurable report formatting and message previews.

### External API Integration

- Groq and OpenRouter APIs for LLM inference.
- Discord bot integration for interactive AI-generated replies.
- LINE Messaging API for Push and Broadcast messaging.
- Telegram Bot API for report delivery.
- Resend API for email delivery and document attachments.

## Application Architecture

The RAG applications combine document processing, local embedding generation, retrieval, and external LLM inference.

```text
PDF / DOCX Documents
        |
        v
Document Extraction & Indexing
        |
        v
Local ONNX Embeddings
        |
        v
Configurable Retrieval Strategy
        |
        v
Retrieved Document Evidence
        |
        v
Groq LLM Answer Generation
        |
        v
Interactive UI / Export / Messaging
```

The Google Sheets reporting application uses a separate structured data processing workflow without requiring an LLM or GPU.

The Discord chatbot uses a separate event-driven workflow: Discord messages → Python bot → OpenRouter API → Discord replies. A CustomTkinter interface controls the bot lifecycle. The advanced console adds local chat, session management and usage monitoring. Both Discord applications use direct document/web context rather than vector-based retrieval.

## Technologies

| Category | Technologies |
| --- | --- |
| Programming | Python |
| Web Interface | Streamlit |
| Desktop Interface | Tkinter, CustomTkinter |
| Embeddings | ONNX Runtime, multilingual embedding models |
| Information Retrieval | Semantic search, TF-IDF, hybrid retrieval and advanced retrieval strategies |
| LLM Integration | Groq API, OpenRouter API |
| Data Processing | Pandas, Google Sheets |
| Messaging & Delivery | LINE, Telegram, Discord, Resend |
| Deployment | Streamlit Community Cloud |
| Version Control | Git, GitHub |

## Delivery Configuration

| Channel | Required Configuration |
| --- | --- |
| LINE | Channel access token; recipient ID for Push or explicit Broadcast selection |
| Telegram | Bot token and numeric chat ID |
| Resend | API key, sender and recipient email addresses |
| Discord | Bot token, Message Content Intent, server permissions, and OpenRouter API key for AI replies |

The reporting applications support message previews and explicit confirmation before delivery.

LINE Broadcast targets all eligible followers and may consume the account's message allowance. Resend's default testing sender has recipient restrictions.

## Repository Structure

```text
rag-api-messaging-integrations/
├── discord-gateway-advanced/
├── discord-openrouter-bot/
├── gsheet-reporting-desktop/
├── rag-reporting-desktop/
├── rag-streamlit-line/
├── rag-tk-line-broadcast/
└── README.md
```

## Running Locally

Each application maintains its own dependencies and execution instructions.

Refer to the corresponding project README to configure a Python environment, install dependencies, and launch the application.

## Security & Privacy

- Never commit API keys, access tokens, or secret configuration files.
- Document embeddings are generated locally within the application environment.
- Selected document evidence is sent to Groq for answer generation.
- Eligible Discord and local chat messages, document excerpts and webpage excerpts are sent to OpenRouter; search queries are sent to DDGS. Use private test servers and non-sensitive documents.
- Selected report content is transmitted to the configured messaging provider.
- Review sensitive content before submitting documents or sending reports.
- Public demonstrations should not expose unrestricted messaging functionality backed by shared credentials.

## Project Status

These applications were developed for educational and experimental purposes.

The Streamlit application is available as a hosted demonstration. The latest desktop reporting versions require further local GUI and live API integration testing.

Both Discord applications have been demonstrated locally using `openrouter/free`. The advanced v3.1 console has known UI and model-response limitations; see its README for details.

API acceptance does not guarantee successful message delivery.

## Related Projects

Explore additional data visualization and interactive web applications in the [Streamlit Applications](../streamlit/) collection.

---

**Maintained by [Athie Lee](https://github.com/athenayun)**