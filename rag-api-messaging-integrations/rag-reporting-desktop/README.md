# Multi-Strategy RAG — Multi-Channel Reporting Desktop

A Python desktop application combining Retrieval-Augmented Generation (RAG), local multilingual embeddings, LLM-based document question answering, and multi-channel report delivery.

The project explores configurable information retrieval, evidence-based answer generation, and the integration of AI workflows with external messaging services.

## Demonstration

This application is designed to run locally. Follow the setup instructions below.

## Features

### Document Processing & RAG

- PDF and DOCX document ingestion.
- Local multilingual embeddings using ONNX Runtime.
- Configurable retrieval strategies.
- Groq LLM integration for answer generation.
- Retrieved source evidence and conversation history.
- Query timestamps and retrieval/generation duration tracking.

### Supported Retrieval Strategies

| Strategy | Approach |
| --- | --- |
| Semantic | Embedding-based similarity retrieval |
| TF-IDF | Lexical relevance retrieval |
| Hybrid | Combination of semantic and lexical retrieval |
| Rerank | Reordering retrieved candidates |
| Multi-query | Retrieval using multiple query formulations |
| Compress | Compression of retrieved context |
| Parent-child | Retrieval using related document chunk levels |
| HyDE | Hypothetical document-based retrieval |

### Reporting & Delivery

- CSV and DOCX chat history exports.
- Independent delivery tabs for LINE, Telegram, and email.
- Configurable report titles, subjects, and introductions.
- Optional inclusion of questions and retrieved evidence.
- Message previews and explicit confirmation.
- CSV and DOCX email attachments.

## Application Architecture

```text
PDF / DOCX
     |
     v
Document Extraction & Indexing
     |
     v
Local ONNX Embeddings
     |
     v
Selected Retrieval Strategy
     |
     v
Retrieved Evidence
     |
     v
Groq LLM
     |
     v
Generated Answer
     |
     +-- Chat History / Local Export
     |
     +-- LINE / Telegram / Email
```

## Technologies

- Python
- CustomTkinter
- ONNX Runtime
- Multilingual embedding models
- Groq API
- LINE Messaging API
- Telegram Bot API
- Resend API

## Running Locally

From this project directory:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python app_tk.py
```

## Usage

1. Configure the Groq API connection.
2. Select and index a PDF or DOCX document.
3. Choose a retrieval strategy.
4. Submit a question and review the generated answer and evidence.
5. Select a delivery channel.
6. Configure credentials, destination, and report content.
7. Refresh the message preview and confirm delivery.

Only the latest answer is sent through the messaging channels. Local CSV and DOCX exports retain the conversation history.

Query duration measures retrieval and answer generation, excluding document indexing and message delivery.

## API Configuration

The application accepts credentials through its interface and supports the following optional environment variables:

```text
GROQ_API_KEY
LINE_CHANNEL_ACCESS_TOKEN
TELEGRAM_BOT_TOKEN
TELEGRAM_CHAT_ID
RESEND_API_KEY
```

### Delivery Options

- **LINE:** Push or Broadcast messaging. Push requires a recipient ID.
- **Telegram:** Bot token and numeric chat ID. Start the bot before sending.
- **Email:** Resend API key, sender, recipient, subject, and optional CSV or DOCX attachments.

Long reports may be split into multiple messages.

Resend's default testing sender is restricted to the account owner's email address. A verified sender domain is required for general delivery.

## Security & Privacy

- Credentials are not saved by the application.
- Never commit API keys or access tokens.
- Embedding generation runs locally.
- Selected document evidence is transmitted to Groq for answer generation.
- Selected report content is transmitted to the chosen messaging provider.
- LINE Broadcast may consume message quota.
- Review confidential information before processing or delivery.

## Project Status & Limitations

- The existing `rag_engine.py` is reused without modification.
- The application has been syntax checked.
- Live GUI and API delivery require further testing.
- API acceptance does not guarantee successful delivery.
- Partial delivery may occur; verify results before retrying.

## Related Projects

- [Streamlit RAG Application](../rag-streamlit-line/)
- [RAG Desktop with LINE Broadcast](../rag-tk-line-broadcast/)
- [Google Sheets Reporting Desktop](../gsheet-reporting-desktop/)

## Navigation

- [RAG, API & Messaging Integrations](../README.md)
- [Portfolio Overview](../../README.md)

---

**Maintained by [Athie Lee](https://github.com/athenayun)**