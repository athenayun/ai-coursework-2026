# Multi-Strategy RAG — Gradio, ONNX & Docker Deployment

An experimental Retrieval-Augmented Generation (RAG) web application combining multilingual ONNX embeddings, configurable retrieval strategies, Groq LLM inference, and Docker-based cloud deployment.

The project investigates the feasibility of running a document question-answering pipeline on resource-constrained cloud infrastructure.

## Deployment Status

The application successfully reached the deployed state on Render after addressing initial memory and dependency compatibility issues.

However, reliable end-to-end document indexing and inference within the free-tier resource limits have not been validated.

The application can be run locally for further experimentation.

For a separate browser-based implementation, see the [Streamlit RAG Application](https://ai-coursework-2026-rag-linebroadcast.streamlit.app/).

## Features

- PDF and DOCX document ingestion.
- Local multilingual embeddings using ONNX Runtime.
- Eight configurable retrieval strategies.
- Lightweight in-memory cosine similarity vector index.
- Groq LLM integration.
- Interactive Gradio conversation history.
- CSV and DOCX exports.
- Docker-based application packaging.
- Build-time embedding model downloads.
- Lazy model initialization.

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
Local ONNX Embedding Model
        |
        v
In-Memory Vector Index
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
Gradio Interface
        |
        +-- Conversation History
        +-- CSV / DOCX Export
```

## Technologies

| Category | Technologies |
| --- | --- |
| Programming | Python |
| Web Interface | Gradio |
| Embedding Runtime | ONNX Runtime |
| Embedding Model | Multilingual MiniLM SentenceTransformer |
| Vector Retrieval | In-memory cosine similarity index |
| LLM Integration | Groq API |
| Model Distribution | Hugging Face |
| Containerization | Docker |
| Cloud Deployment | Render |

## Embedding Model

The application uses the following multilingual embedding model:

[`Xenova/paraphrase-multilingual-MiniLM-L12-v2`](https://huggingface.co/Xenova/paraphrase-multilingual-MiniLM-L12-v2)

ONNX-based inference was introduced as a lightweight alternative for embedding generation under constrained cloud resources.

The application does not require a Cohere API key or remote embedding service.

## Project Structure

```text
rag-gradio-render-app/
├── app.py
├── rag_engine.py
├── Dockerfile
├── render.yaml
├── requirements.txt
└── README.md
```

## Running Locally

From this project directory:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python app.py
```

Enter a Groq API key through the application interface, upload a supported document, index its content, and submit a question.

The `GROQ_API_KEY` environment variable is optional.

Never commit real API credentials to GitHub.

## Docker & Cloud Deployment

The application includes a Dockerfile for containerized deployment.

The Docker build downloads the required ONNX embedding model files. The embedding model is initialized during the first document indexing operation.

### Render Configuration

| Setting | Value |
| --- | --- |
| Repository | `athenayun/ai-coursework-2026` |
| Branch | `main` |
| Root Directory | `gradio/rag-gradio-render-app` |
| Runtime | Docker |
| Instance | Free-tier experimental deployment |

A `render.yaml` configuration file is included for deployment reference.

## Deployment Experiments & Resource Constraints

The project explores the challenges of deploying an AI application under limited CPU and memory resources.

### Observed Challenges

| Challenge | Investigation / Outcome |
| --- | --- |
| Initial memory exhaustion | Investigated lightweight ONNX-based embeddings |
| Dependency compatibility | Adjusted Gradio compatibility issues |
| Application startup | Successfully reached the deployed state |
| Document indexing | Remained slow on the resource-constrained cloud instance |
| Local versus cloud execution | Local Apple Silicon execution was substantially more responsive during manual testing |
| End-to-end cloud inference | Not fully validated |

### Engineering Considerations

- Lightweight embedding model selection.
- Memory-constrained inference.
- Lazy model initialization.
- Build-time model downloads.
- Containerized dependency management.
- Cloud versus local execution behavior.
- Deployment troubleshooting.

### Memory Limitations

The deployment experiment targeted a Render free-tier instance with 512 MiB of RAM.

ONNX Runtime, tokenizer resources, model weights, Gradio, and Python dependencies all contribute to memory consumption.

Successful application startup does not guarantee sufficient resources for document indexing and inference.

The fallback unquantized `onnx/model.onnx` model may exceed the available memory budget.

No formal memory or inference performance benchmark has been completed.

## Security & Limitations

- The application uses an in-memory cosine similarity index rather than a persistent vector database.
- Indexed documents and conversation history are temporary and may be lost during restarts or service spin-down.
- PDF support is limited to selectable text; OCR is not implemented.
- Advanced retrieval strategies may require additional Groq API requests.
- API rate limits and context length restrictions may affect answer generation.
- Character-based prompt limits do not guarantee compliance with model token limits.
- Document embeddings are generated within the application environment.
- Retrieved document evidence is transmitted to Groq for answer generation.
- No user authentication is implemented.
- Avoid using sensitive documents or unrestricted shared API credentials in public deployments.
- Production security, persistence, and end-to-end reliability have not been validated.

## Related Projects

- [Multi-Strategy RAG — Streamlit](../../rag-api-messaging-integrations/rag-streamlit-line/)
- [Multi-Channel RAG Reporting Desktop](../../rag-api-messaging-integrations/rag-reporting-desktop/)
- [RAG, API & Messaging Integrations](../../rag-api-messaging-integrations/)

## Navigation

- [Gradio Applications](../README.md)
- [Portfolio Overview](../../README.md)

---

**Maintained by [Athie Lee](https://github.com/athenayun)**