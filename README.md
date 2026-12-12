# AI Coursework 2026

A collection of hands-on Python coursework and applied AI projects, extended into documented applications and reproducible experiments. The repository covers computer vision, pretrained model inference, retrieval-augmented generation (RAG), LLM-powered applications, data exploration, desktop interfaces, and external API integrations.

The focus is on practical AI application engineering: integrating models and services, configuring inference pipelines, processing data, evaluating selected workloads, and building usable interfaces.

## Project Categories

| Category | Technical Focus |
| --- | --- |
| [Computer Vision](computer-vision/) | 15 applications: classical image processing, object detection, pose estimation, facial landmarks, OCR, and inference benchmarking |
| [RAG, API & Messaging Integrations](rag-api-messaging-integrations/) | Document Q&A, retrieval strategies, LLM integration, structured reporting, Discord bots, and multi-channel delivery |
| [Gradio](gradio/) | Interactive AI and data applications, web deployment, and RAG deployment experiments |
| [Streamlit](streamlit/) | Five data applications covering e-commerce analysis, parking visualization, and ESG exploration |
| [Tkinter](tkinter/) | Desktop applications, graphical interfaces, web scraping, and data processing |

## Featured Projects

### Computer Vision & Inference Engineering

| Project | Highlights |
| --- | --- |
| [YOLOv8 Pose Estimation](computer-vision/deep-learning-inference/yolov8-pose-estimation/) | Human keypoint estimation, confidence filtering, CPU/MPS inference benchmarking, and video-based keypoint analysis |
| [YOLO Pose Fall Detection](computer-vision/deep-learning-inference/yolo-pose-fall-detection/) | Pose estimation, person tracking, geometric posture analysis, and temporal alert logic |
| [Image Comparison](computer-vision/opencv/image-comparison/) | SIFT feature matching, RANSAC, image registration, SSIM, and candidate defect localization |
| [YOLOv5 and MediaPipe Body Part Detection](computer-vision/deep-learning-inference/yolov5-mediapipe-body-part-detection/) | Independent object detection and pose estimation pipelines with anatomical region visualization |
| [YOLO License Plate Recognition](computer-vision/deep-learning-inference/yolo-license-plate-recognition/) | Two-stage plate detection and OCR using YOLO, FastPlateOCR, and ONNX Runtime |

Explore all nine classical computer vision applications and six deep learning inference applications in the [Computer Vision collection](computer-vision/).

### LLM Applications, RAG & API Integrations

| Project | Highlights |
| --- | --- |
| [RAG Reporting Desktop](rag-api-messaging-integrations/rag-reporting-desktop/) | Document Q&A with local ONNX embeddings, eight retrieval strategies, Groq, and LINE/Telegram/email delivery |
| [Discord OpenRouter Bot](rag-api-messaging-integrations/discord-openrouter-bot/) | CustomTkinter controller, Discord bot integration, LLM chat, PDF Q&A, and web search |
| [Discord Gateway Advanced](rag-api-messaging-integrations/discord-gateway-advanced/) | Gateway dashboard, local chat, conversational memory, PDF Q&A, and webpage Q&A |
| [Google Sheets Reporting Desktop](rag-api-messaging-integrations/gsheet-reporting-desktop/) | Spreadsheet queries, table previews, file exports, and multi-channel reporting |
| [Streamlit RAG & LINE Broadcast](rag-api-messaging-integrations/rag-streamlit-line/) | Document retrieval, Groq integration, and LINE broadcast delivery |
| [Gradio RAG Deployment Experiment](gradio/rag-gradio-render-app/) | Local ONNX embeddings, multiple retrieval strategies, document uploads, and report exports |

### Data Applications & Web Deployment

| Project | Highlights |
| --- | --- |
| [E-commerce Price Comparison](streamlit/ecommerce-price-comparison/) | Interactive product price comparison |
| [MOMO Price Analyzer](streamlit/momo-price-analyzer/) | E-commerce price data exploration |
| [PChome Price Analyzer](streamlit/pchome-price-analyzer/) | Product price analysis and visualization |
| [Tainan Parking Dashboard](streamlit/tainan_parking_dashboard/) | Parking data visualization |
| [ESG Render Deployment](gradio/esg-render-deployment/) | ESG data exploration and web deployment |

## Live Demos

Selected Streamlit applications have hosted demonstrations. See the [Streamlit collection](streamlit/) for the individual application links.

- [ESG Dashboard](https://ai-coursework-2026-esg.streamlit.app/)
- [RAG & LINE Broadcast](https://ai-coursework-2026-rag-linebroadcast.streamlit.app/)

Other deployment experiments and local demonstrations are documented in their respective project directories. Hosted services may sleep, require credentials, or become unavailable.

## Technical Stack

| Area | Technologies & Techniques |
| --- | --- |
| Programming & Data | Python, NumPy, Pandas, data processing, web scraping |
| Classical Computer Vision | OpenCV, Scikit-image, segmentation, SIFT, RANSAC, geometric estimation |
| Deep Learning Inference | PyTorch, YOLOv5, Ultralytics YOLO, MediaPipe, FastPlateOCR |
| Inference Runtime | PyTorch MPS, CPU/CUDA device selection where supported, ONNX Runtime |
| LLM & RAG | Local ONNX embeddings, document retrieval, Groq, OpenRouter, conversational memory |
| Application Interfaces | Streamlit, Gradio, Tkinter, CustomTkinter |
| External Integrations | Discord, LINE, Telegram, Resend, Google Sheets |
| Experimentation & Deployment | Jupyter Notebook, Matplotlib, FFmpeg, Streamlit Community Cloud, Render |

## Repository Structure

```text
ai-coursework-2026/
├── computer-vision/
│   ├── opencv/
│   └── deep-learning-inference/
├── gradio/
├── streamlit/
├── tkinter/
├── rag-api-messaging-integrations/
└── README.md
```

## Getting Started

Each application is independent. Navigate to its directory and follow its README for dependencies, model downloads, configuration, and execution commands.

For applications providing a requirements file:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Some applications require pretrained model files, API credentials, external services, or network access. The primary local development environment is macOS on Apple Silicon; platform-specific requirements are documented where applicable.

## Documentation & Verification

Individual projects include relevant combinations of source code, installation instructions, configurable execution commands, screenshots, annotated outputs, GIF demonstrations, technical explanations, and selected experiments.

- Computer vision applications include local inference and visual demonstrations; selected pose estimation experiments compare CPU and MPS performance.
- LLM and reporting applications document their retrieval workflows, API integrations, and demonstrated functionality.
- Deployment experiments and advanced features, including session management, have varying levels of runtime validation. Refer to individual READMEs for specific verification status and limitations.

## Security, Licensing & Scope

Never commit API keys, access tokens, private documents, or virtual environments. Review data before sending it to external providers. Third-party models, dependencies, datasets, and demonstration media are subject to their respective licenses and redistribution requirements.

These applications are educational implementations and prototypes, not production-validated systems. The computer vision collection focuses on classical algorithms and pretrained inference, with selected inference benchmarks rather than additional model training. Dedicated model-training and machine learning engineering projects are maintained separately.
