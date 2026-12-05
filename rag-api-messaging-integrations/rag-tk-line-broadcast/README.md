# Multi-Strategy RAG — Desktop with LINE Broadcast

A Python desktop application combining document question answering, local ONNX embeddings, configurable retrieval strategies, and LINE Broadcast messaging.

The project demonstrates the integration of retrieval-augmented generation with a desktop interface and external messaging APIs.

## Demonstration

This application is designed to run locally. Follow the setup instructions below.

## Features

- PDF and DOCX document ingestion.
- Local multilingual embeddings using ONNX Runtime.
- Eight configurable retrieval strategies.
- Groq LLM integration.
- Interactive document question answering.
- Scrollable sidebar and document indexing progress log.
- Conversation history.
- CSV and DOCX exports.
- LINE Broadcast with explicit confirmation.

## Supported Retrieval Strategies

- Semantic retrieval
- TF-IDF retrieval
- Hybrid retrieval
- Reranking
- Multi-query retrieval
- Context compression
- Parent-child retrieval
- HyDE

## Technologies

- Python
- Tkinter
- ONNX Runtime
- Multilingual embedding models
- Groq API
- LINE Messaging API

## Running Locally

From this project directory:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python app_tk.py
```

## Usage

1. Enter a Groq API key.
2. Select **Connect / Fetch Models**.
3. Select and index a PDF or DOCX document.
4. Choose a retrieval strategy and submit a question.
5. Review the generated answer.
6. Enter a LINE Messaging API channel access token.
7. Select **Broadcast Last Answer to LINE**.
8. Review and explicitly confirm the broadcast.

## LINE Broadcast Behavior

- Broadcast messages are sent to all eligible followers of the configured LINE Official Account.
- No recipient ID or webhook is required.
- The application does not send private replies to individual LINE users.
- Answers longer than 500 characters are truncated for broadcasting.
- Full answers remain available in the desktop interface and local exports.
- Broadcast messages may consume the account's monthly message allowance.

## Security & Privacy

- LINE access tokens are not written to a file by the application.
- Never commit API credentials to GitHub.
- Use a test LINE Official Account during development.
- Embedding generation runs locally using ONNX.
- Selected document evidence is sent to Groq for answer generation.
- A successful LINE API response indicates acceptance of the broadcast request, not confirmed delivery to every follower.

No Cohere API key is required.

## Related Projects

- [Streamlit RAG Application](../rag-streamlit-line/)
- [Multi-Channel RAG Reporting Desktop](../rag-reporting-desktop/)

## Navigation

- [RAG, API & Messaging Integrations](../README.md)
- [Portfolio Overview](../../README.md)

---

**Maintained by [Athie Lee](https://github.com/athenayun)**