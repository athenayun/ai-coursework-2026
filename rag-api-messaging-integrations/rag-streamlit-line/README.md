# Multi-Strategy RAG + LINE Broadcast — Streamlit

An interactive web application for document question answering using Retrieval-Augmented Generation (RAG), local multilingual embeddings, configurable retrieval strategies, and LLM-based answer generation.

The application extends the desktop RAG implementation into a browser-based interface while reusing the existing retrieval engine and LINE messaging module.

## Live Demo

[Launch Multi-Strategy RAG Application](https://ai-coursework-2026-rag-linebroadcast.streamlit.app/)

*The application may require a moment to initialize after periods of inactivity. API credentials may be required to access certain features.*

## Features

- PDF and DOCX document upload and extraction.
- Local multilingual embeddings using ONNX Runtime.
- Eight configurable retrieval strategies.
- Groq LLM integration.
- Retrieved document evidence.
- Interactive conversation history.
- CSV and DOCX exports.
- Document indexing progress messages.
- LINE Broadcast integration with a 500-character preview and explicit confirmation.

## Supported Retrieval Strategies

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

## Application Architecture

```text
PDF / DOCX Upload
        |
        v
Document Extraction
        |
        v
Local ONNX Embeddings & Indexing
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
Streamlit Interface
        |
        +-- Conversation History
        +-- CSV / DOCX Export
        +-- Optional LINE Broadcast
```

## Technologies

- Python
- Streamlit
- ONNX Runtime
- Multilingual embedding models
- Groq API
- LINE Messaging API
- Hugging Face model distribution
- Streamlit Community Cloud

No Cohere API key or PyTorch installation is required.

## Running Locally

From this project directory:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
streamlit run app.py
```

The first ONNX model initialization downloads the required model files from Hugging Face.

## Usage

1. Configure a Groq API key.
2. Upload a PDF or DOCX document.
3. Index the document.
4. Select a retrieval strategy.
5. Submit a question.
6. Review the generated answer and retrieved evidence.
7. Export the conversation or optionally configure LINE Broadcast.

## Deployment

The application is deployed on Streamlit Community Cloud using the following configuration:

| Setting | Value |
| --- | --- |
| Repository | `athenayun/ai-coursework-2026` |
| Branch | `main` |
| Main file path | `rag-api-messaging-integrations/rag-streamlit-line/app.py` |

The application can be deployed directly from GitHub without using GitHub Codespaces.

### Secrets Configuration

For authorized or private deployments, credentials can be configured through Streamlit Secrets:

```toml
GROQ_API_KEY = "your-groq-api-key"
LINE_CHANNEL_ACCESS_TOKEN = "your-line-channel-access-token"
```

Never commit real credentials, `.env` files, or `.streamlit/secrets.toml` to GitHub.

For unrestricted public demonstrations, do not configure shared LINE Broadcast credentials. Use individual user-provided credentials or restrict access appropriately. Shared Groq credentials also require suitable access and usage controls.

## LINE Broadcast

LINE Broadcast sends messages to all eligible followers of the configured LINE Official Account.

This application does not receive questions from LINE and does not implement a webhook or private bot replies.

Broadcasting may consume the account's monthly message allowance.

## Hosting & Resource Considerations

- ONNX inference runs within the application environment. For the hosted demo, this is the Streamlit server rather than the visitor's computer.
- Initial model downloads and document indexing may require additional time.
- Cloud memory and storage limits may affect application performance.
- Each browser session maintains its own in-memory document index and conversation history.
- Application restarts may clear session state.

## Security & Privacy

- Local embedding generation does not mean the entire RAG pipeline is offline.
- Selected document evidence is sent to Groq for answer generation.
- Broadcast content is transmitted to LINE.
- Avoid uploading sensitive documents to unrestricted public demonstrations.
- Do not enable unrestricted public broadcasts using shared credentials.

## Related Projects

- [RAG Desktop with LINE Broadcast](../rag-tk-line-broadcast/)
- [Multi-Channel RAG Reporting Desktop](../rag-reporting-desktop/)

## Navigation

- [RAG, API & Messaging Integrations](../README.md)
- [Portfolio Overview](../../README.md)

---

**Maintained by [Athie Lee](https://github.com/athenayun)**