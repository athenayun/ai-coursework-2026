# Multi-Strategy RAG Desktop

A standalone desktop document question-answering application using local multilingual MiniLM ONNX embeddings and Groq for answer generation. It shares the retrieval engine design of the Gradio Render implementation without requiring Gradio, Docker, Cohere or PyTorch.

[Back to Tkinter Applications](../README.md)

## Application Preview

![Multi-Strategy RAG Desktop screenshot](./screenshots/document-qa.png)

*The preview demonstrates semantic retrieval with Top-K = 3, a generated answer and retrieved PDF evidence.*

## Features

- Import and index PDF or DOCX documents.
- Choose among eight retrieval strategies and configure Top-K.
- Generate answers using a selectable Groq chat model.
- Display retrieved evidence and conversation history.
- Export results to CSV or DOCX.

## Technologies

Python, Tkinter, ONNX Runtime, multilingual MiniLM embeddings, Groq API, PDF/DOCX processing.

## Application Architecture

```text
PDF / DOCX → Text chunks → Local ONNX embeddings
                                 ↓
Question → Retrieval strategy → Selected evidence → Groq → Answer
```

Related implementations: [Gradio RAG](../../gradio/rag-gradio-render-app/) and [RAG & messaging integrations](../../rag-api-messaging-integrations/).

## Running Locally

Run the following commands from this application’s directory. A Python installation with working Tk support is required. Python 3.12 is the documented pyenv option.

```bash
python3 -m tkinter
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python app_tk.py
```

## Usage

Enter a Groq API key and click **Connect / Fetch Models**. Select a PDF or DOCX and click **Index Document**. The first indexing run downloads the ONNX model from Hugging Face. Choose a retrieval strategy, Top-K and chat model, then ask a question.

## Platform Compatibility

Local execution has been demonstrated on macOS. Windows and Linux compatibility has not been formally validated; platform-specific dependency or configuration changes may be required.

## Limitations

Scanned PDFs without selectable text are not supported (no OCR). Indexing is capped at 120 parent and 400 child chunks; prompt context is limited by characters rather than tokens. Advanced strategies may consume more Groq quota. Documents and records stay in memory locally, but retrieved excerpts are sent to Groq. Never commit API keys. The screenshot demonstrates one successful workflow, not full validation of every strategy or integration.

This is an educational desktop application, not a hosted web demo or production service.
