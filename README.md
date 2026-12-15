# NEXORA — AI-Powered Document Intelligence Platform

<p align="center">

**Transform static PDF documents into searchable, context-aware knowledge.**

A local-first Retrieval-Augmented Generation (RAG) platform that combines semantic search, vector databases, and locally hosted Large Language Models to generate grounded answers with verifiable document citations.

</p>

<p align="center">

![Python](https://img.shields.io/badge/Python-3.11-blue?logo=python)
![Streamlit](https://img.shields.io/badge/Framework-Streamlit-FF4B4B?logo=streamlit)
![RAG](https://img.shields.io/badge/AI-Retrieval%20Augmented%20Generation-purple)
![Vector Database](https://img.shields.io/badge/Vector%20DB-ChromaDB-green)
![LLM](https://img.shields.io/badge/LLM-LM%20Studio-orange)
![Status](https://img.shields.io/badge/Status-Deployed-success)

</p>

---

## Table of Contents

- [Overview](#overview)
- [Why NEXORA?](#why-nexora)
- [Live Application](#live-application)
- [Key Features](#key-features)
- [System Architecture](#system-architecture)
- [How It Works](#how-it-works)
- [Technology Stack](#technology-stack)
- [Project Structure](#project-structure)
- [Installation and Setup](#installation-and-setup)
- [Usage](#usage)
- [Evaluation and Testing](#evaluation-and-testing)
- [Security and Data Handling](#security-and-data-handling)
- [Known Limitations](#known-limitations)
- [Future Improvements](#future-improvements)

---

## Overview

NEXORA is an AI-powered document intelligence platform designed to make information stored in PDF documents easier to access, understand, and retrieve.

Traditional document workflows often require users to manually search through multiple files, identify relevant information, and interpret lengthy content.

NEXORA addresses this problem through a Retrieval-Augmented Generation (RAG) architecture.

Users can upload PDF documents, automatically extract and process their contents, generate semantic embeddings, and store them in a persistent vector database. When a question is submitted, the platform retrieves relevant document passages and provides them as context to a Large Language Model (LLM).

The generated response includes document references and page-level citations, allowing users to trace answers back to their original sources.

**Core idea:** Instead of asking an AI model to answer from its general knowledge, NEXORA first retrieves relevant information from the user's documents and generates answers grounded in that information.

## Why NEXORA?

As organizations accumulate policies, reports, technical documentation, manuals, and operational records, finding specific information becomes increasingly difficult.

NEXORA explores how modern AI techniques can turn these static documents into an interactive knowledge system.

It focuses on:

- Reducing manual document-search effort.
- Improving access to information distributed across multiple PDFs.
- Grounding generated responses in retrieved document content.
- Providing traceable references for generated answers.
- Supporting local LLM inference to reduce dependence on external AI APIs.
- Creating a modular foundation that can be extended into a larger document intelligence system.

## Live Application

Experience NEXORA in action:

<p align="center">
  <a href="https://nexora-9s6vxq2gkrfqoxtslfaeju.streamlit.app/">
    <img src="https://img.shields.io/badge/🚀_Launch_NEXORA-Live_Demo-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white" alt="Launch NEXORA Live Demo"/>
  </a>
  <a href="https://github.com/RagaSandhiya05/NEXORA">
    <img src="https://img.shields.io/badge/💻_Explore_Source_Code-GitHub-181717?style=for-the-badge&logo=github&logoColor=white" alt="Explore NEXORA Source Code"/>
  </a>
</p>

<p align="center">
  <em>From static documents to intelligent, context-aware answers.</em>
</p>


## Key Features

### 1. PDF Document Ingestion
- Upload PDF documents through the Streamlit interface.
- Extract text while preserving document names and page information.
- Clean and normalize extracted text.
- Process documents into manageable text chunks.

### 2. Semantic Embeddings
- Generate vector embeddings using FastEmbed.
- Use the BAAI/bge-small-en-v1.5 embedding model.
- Support semantic matching beyond exact keyword searches.
- Run embedding generation on CPU.

### 3. Vector Database Integration
- Store document embeddings using ChromaDB.
- Maintain document metadata, including source and page number.
- Perform similarity-based retrieval.
- Persist indexed data locally during local execution.

### 4. Retrieval-Augmented Generation
- Retrieve relevant passages based on user questions.
- Construct context-aware prompts.
- Generate responses using an OpenAI-compatible LLM interface.
- Ground answers in retrieved document content.

### 5. Source Citation and Validation
- Associate retrieved passages with source identifiers.
- Display document names and page references.
- Validate citations against retrieved source information.
- Make generated answers easier to verify.

### 6. Intelligent Fallback Handling
- Evaluate whether retrieved context sufficiently supports an answer.
- Avoid presenting unsupported information as verified fact.
- Provide fallback responses for questions outside the available document knowledge.

### 7. Interactive Dashboard
- Dark-themed Streamlit interface.
- Document management and upload workflow.
- AI-powered question-answering interface.
- Reusable UI components and custom styling.
- Document and query-related insights.

### 8. Evaluation and Testing
- Unit tests for individual modules.
- Integration tests for the RAG pipeline.
- Evaluation cases for answer generation and unsupported questions.
- Retrieval comparison across different Top-K settings.

---

## System Architecture

NEXORA follows a modular Retrieval-Augmented Generation architecture that separates document ingestion, embedding generation, retrieval, answer generation, and presentation.

### Architecture Diagram

```mermaid
%%{init: {
  "theme": "base",
  "themeVariables": {
    "background": "#ffffff",
    "primaryColor": "#eff6ff",
    "primaryTextColor": "#172554",
    "primaryBorderColor": "#93c5fd",
    "lineColor": "#64748b",
    "secondaryColor": "#f5f3ff",
    "secondaryTextColor": "#312e81",
    "secondaryBorderColor": "#c4b5fd",
    "tertiaryColor": "#ecfdf5",
    "tertiaryTextColor": "#064e3b",
    "tertiaryBorderColor": "#86efac",
    "fontFamily": "Arial",
    "fontSize": "14px"
  },
  "flowchart": {
    "curve": "basis",
    "nodeSpacing": 35,
    "rankSpacing": 50,
    "padding": 16,
    "htmlLabels": true
  }
}}%%

flowchart TB

    USER(["👤 User"])

    subgraph INGEST["① DOCUMENT INGESTION PIPELINE"]
        direction LR
        PDF["PDF Documents"]
        EXTRACT["Text Extraction<br/>PyMuPDF"]
        CLEAN["Text Cleaning<br/>& Normalization"]
        CHUNK["Text Chunking<br/>180 words · 30 overlap"]
        EMBED["Embedding Generation<br/>FastEmbed · BGE"]
        DB[("ChromaDB<br/>Vector Store")]

        PDF --> EXTRACT
        EXTRACT --> CLEAN
        CLEAN --> CHUNK
        CHUNK --> EMBED
        EMBED --> DB
    end

    subgraph RETRIEVE["② RETRIEVAL PIPELINE"]
        direction LR
        QUESTION["User Question"]
        QUERY["Query Embedding"]
        SEARCH["Semantic Similarity<br/>Search"]
        CONTEXT["Relevant Context<br/>Top-K Chunks"]

        QUESTION --> QUERY
        QUERY --> SEARCH
        DB --> SEARCH
        SEARCH --> CONTEXT
    end

    subgraph GENERATE["③ ANSWER GENERATION PIPELINE"]
        direction LR
        PROMPT["Context + Prompt<br/>Construction"]
        LLM["Large Language Model<br/>Qwen3 · LM Studio locally"]
        CHECK["Answerability<br/>Evaluation"]
        ANSWER["Grounded Answer<br/>Generation"]
        CITE["Citation Validation<br/>Source + Page"]

        PROMPT --> LLM
        LLM --> CHECK
        CHECK --> ANSWER
        ANSWER --> CITE
    end

    UI["Streamlit Interface<br/>Interactive Dashboard"]

    USER --> PDF
    USER --> QUESTION
    CONTEXT --> PROMPT
    CITE --> UI

    classDef input fill:#eff6ff,stroke:#60a5fa,color:#1e3a8a,stroke-width:1.5px
    classDef process fill:#f5f3ff,stroke:#a78bfa,color:#4c1d95,stroke-width:1.5px
    classDef storage fill:#ecfdf5,stroke:#34d399,color:#065f46,stroke-width:2px
    classDef output fill:#fff7ed,stroke:#fb923c,color:#9a3412,stroke-width:1.5px
    classDef interface fill:#e0f2fe,stroke:#0284c7,color:#0c4a6e,stroke-width:2px

    class USER,PDF,QUESTION input
    class EXTRACT,CLEAN,CHUNK,EMBED,QUERY,SEARCH,CONTEXT,PROMPT,LLM,CHECK,ANSWER process
    class DB storage
    class CITE output
    class UI interface

    style INGEST fill:#f8fbff,stroke:#bfdbfe,stroke-width:1.5px
    style RETRIEVE fill:#faf8ff,stroke:#c4b5fd,stroke-width:1.5px
    style GENERATE fill:#f8fffb,stroke:#a7f3d0,stroke-width:1.5px
```


### Design Approach

The system is divided into independent modules:

| Layer | Responsibility |
|---|---|
| Presentation | Streamlit dashboard and user interaction |
| Ingestion | PDF extraction, cleaning, and chunking |
| Embeddings | Semantic vector generation |
| Storage | ChromaDB vector persistence |
| Retrieval | Similarity-based document search |
| Generation | Context-aware LLM responses |
| Validation | Answerability checks and citation verification |
| Evaluation | Unit, integration, and RAG evaluation tests |

This modular structure makes individual components easier to test, maintain, and extend.

## How It Works

NEXORA follows two primary workflows.

### Workflow 1: Document Indexing

1. A user uploads a PDF document.
2. PyMuPDF extracts text from each page.
3. The text-cleaning module normalizes the extracted content.
4. The chunker divides text into smaller overlapping sections.
5. FastEmbed converts each chunk into a numerical vector representation.
6. ChromaDB stores the vectors along with source and page metadata.

**Current retrieval configuration:**

| Parameter | Value |
|---|---:|
| Embedding model | BAAI/bge-small-en-v1.5 |
| Embedding dimensions | 384 |
| Chunk size | 180 words |
| Chunk overlap | 30 words |
| Default Top-K | 5 |
| Vector distance metric | Cosine |

### Workflow 2: Question Answering

1. The user submits a natural-language question.
2. The question is converted into an embedding.
3. ChromaDB retrieves the most relevant document chunks.
4. The retrieved passages are assembled into contextual information.
5. The prompt builder prepares the context and user question.
6. The configured LLM generates a response.
7. The answerability handler checks whether the available evidence supports an answer.
8. Citation management validates the document references.
9. The Streamlit interface displays the answer and its supporting sources.

This approach helps reduce unsupported responses by grounding generation in retrieved documents.

---

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.11 | Core application development |
| Streamlit | Interactive web interface |
| PyMuPDF | PDF text extraction |
| FastEmbed | Text embedding generation |
| BAAI/bge-small-en-v1.5 | Embedding model |
| ChromaDB | Vector database |
| LM Studio | Local LLM serving |
| Qwen3 1.7B | Local language model configuration |
| OpenAI Python SDK | OpenAI-compatible LLM communication |
| Pydantic | Configuration and data validation |
| Pandas | Data handling |
| Plotly | Interactive analytics |
| python-dotenv | Environment configuration |
| Pytest / unittest | Testing |

---

## Project Structure

```text
NEXORA/
│
├── data/
│   ├── pdfs/
│   │   └── .gitkeep
│   │
│   └── sample_pdfs/
│       ├── 01_Company_Overview.pdf
│       ├── 02_Product_Documentation.pdf
│       ├── 03_Employee_Handbook.pdf
│       ├── 04_Leave_Attendance_Policy.pdf
│       ├── 05_Employee_Onboarding_SOP.pdf
│       ├── 06_IT_Security_Policy.pdf
│       ├── 07_Data_Management_Policy.pdf
│       ├── 08_Incident_Response_Guide.pdf
│       ├── 09_Software_Development_SOP.pdf
│       ├── 10_API_Integration_Guide.pdf
│       ├── 11_Customer_Support_SOP.pdf
│       └── 12_Project_Management_Guide.pdf
│
├── evaluation/
│   └── __init__.py
│
├── scripts/
│   ├── generate_sample_pdfs.py
│   ├── index_documents.py
│   ├── retrieval_comparison.py
│   ├── run_ingestion.py
│   ├── test_embeddings.py
│   ├── test_local_llm.py
│   └── test_retrieval.py
│
├── src/
│   ├── embeddings/
│   │   ├── __init__.py
│   │   └── embedder.py
│   │
│   ├── evaluation/
│   │   ├── __init__.py
│   │   └── run_rag_evaluation.py
│   │
│   ├── ingestion/
│   │   ├── __init__.py
│   │   ├── chunker.py
│   │   ├── document_indexer.py
│   │   ├── pdf_loader.py
│   │   └── text_cleaner.py
│   │
│   ├── llm/
│   │   ├── __init__.py
│   │   └── llm_client.py
│   │
│   ├── rag/
│   │   ├── __init__.py
│   │   ├── answer_generator.py
│   │   ├── citation_manager.py
│   │   ├── fallback_handler.py
│   │   ├── prompt_builder.py
│   │   ├── rag_pipeline.py
│   │   └── retriever.py
│   │
│   └── vectorstore/
│       ├── __init__.py
│       └── chroma_store.py
│
├── tests/
│   ├── test_answer_generator.py
│   ├── test_citation_manager.py
│   ├── test_fallback_handler.py
│   ├── test_llm_connection.py
│   ├── test_prompt_builder.py
│   ├── test_rag_answer.py
│   ├── test_rag_pipeline.py
│   └── test_rag_retriever.py
│
├── .env.example
├── .gitignore
├── app.py
├── components.py
├── data.py
├── requirements.txt
└── theme.py
```

---

## Installation and Setup

### Prerequisites

Install the following:

- Python 3.11
- Git
- LM Studio
- A compatible local language model downloaded through LM Studio

### 1. Clone the Repository

```bash
git clone https://github.com/RagaSandhiya05/NEXORA.git

cd NEXORA
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\activate
```

### 3. Install Dependencies

```bash
python -m pip install --upgrade pip

pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file from the example configuration.

Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Configure the following values:

```env
APP_NAME=NEXORA

LM_STUDIO_BASE_URL=http://127.0.0.1:1234/v1
LM_STUDIO_API_KEY=lm-studio

LLM_MODEL=qwen3-1.7b

EMBEDDING_MODEL=BAAI/bge-small-en-v1.5
EMBEDDING_DEVICE=cpu

CHROMA_PERSIST_DIR=./chroma_db
CHROMA_COLLECTION_NAME=nexora_documents
```

Do not commit your `.env` file or expose API keys and other credentials.

### 5. Start LM Studio

1. Open LM Studio.
2. Download and load the configured Qwen3 model.
3. Start the local inference server.
4. Confirm that the server is listening at:

```text
http://127.0.0.1:1234/v1
```

Make sure the configured model ID matches the model identifier exposed by your LM Studio server.

### 6. Index the Sample Documents

```bash
python scripts/index_documents.py
```

This command processes the available sample PDFs, generates embeddings, and stores the indexed content in ChromaDB.

### 7. Launch NEXORA

```bash
streamlit run app.py
```

Open the local URL displayed in your terminal, normally:

```text
http://localhost:8501
```

Alternatively, on Windows, launch the application using:

```powershell
.\run_nexora.bat
```

---

## Usage

### Example 1: Index a Document

Upload a PDF through the Document Management section.

Example indexing output:

```text
1 PDF file(s) saved successfully.

Successfully indexed Solution Methodology AI Agent.pdf

Pages processed: 5
Chunks created: 9
Chunks indexed: 9
```

### Example 2: Ask a Question

Example question:

```text
How many annual leave days are provided to employees?
```

Illustrative answer from the synthetic demonstration corpus:

```text
The synthetic demonstration document states that
annual leave is allocated as 18 working days.

Source: 04_Leave_Attendance_Policy.pdf
Page: 1
Citation: [S2]
```

NEXORA also clarifies that synthetic demonstration values are not actual organizational policies.

### Example 3: Questions Outside the Document Knowledge

```text
What is the stock price of a particular company?
```

If the indexed documents do not contain relevant supporting information, NEXORA uses its fallback mechanism instead of treating unsupported information as document-backed knowledge.

---

## Evaluation and Testing

Testing was performed across individual modules, integrated RAG workflows, and sample evaluation questions.

### Unit and Integration Tests

Run the complete test suite:

```bash
python -m unittest discover -s tests -v
```

### RAG Evaluation

Run:

```bash
python -m src.evaluation.run_rag_evaluation
```

### Retrieval Comparison

Run:

```bash
python scripts/retrieval_comparison.py
```

This script compares retrieval results across different Top-K configurations.

### Recorded Development Results

| Validation | Result |
|---|---:|
| Unit and integration tests | 35/35 passed |
| RAG evaluation cases | 5/5 passed |
| Retrieval comparison | Top-K 3, 5, and 7 |
| PDF indexing example | 9/9 chunks indexed |
| Citation validation | Successfully verified |

*These are recorded development-test results, not a guarantee of production accuracy or performance across arbitrary documents.*

---

## Security and Data Handling

NEXORA is designed with local-first document processing in mind.

- Environment variables are stored outside source control.
- `.env` is excluded through `.gitignore`.
- Uploaded documents are excluded from Git tracking.
- The local ChromaDB directory is excluded from Git tracking.
- Synthetic demonstration documents are used for portfolio demonstrations.
- Local LLM inference avoids sending document content to an external LLM API during local execution.

For cloud deployment, document handling and model-provider data policies depend on the configured cloud environment and should be reviewed before uploading confidential information.

---

## Known Limitations

- PDF text extraction may not work reliably with scanned documents that require OCR.
- Retrieval quality depends on document quality, chunking, embedding models, and question formulation.
- The current implementation uses a fixed chunking strategy rather than adaptive chunking.
- The local Qwen3 1.7B model has limited reasoning capacity compared with larger models.
- CPU-based embedding and local LLM inference may be slower on resource-constrained machines.
- The demonstration evaluation dataset is small and does not represent comprehensive real-world benchmarking.
- Cloud-hosted deployments have resource, storage, and model-provider constraints.
- The current system is a document-assistance prototype, not a production enterprise knowledge-management solution.

---

## Future Improvements

Potential enhancements include:

- OCR support for scanned PDFs.
- Hybrid search combining semantic and keyword retrieval.
- Reranking to improve passage relevance.
- Adaptive chunking and retrieval optimization.
- Multi-document conversational memory.
- More comprehensive RAG evaluation using metrics such as faithfulness, answer relevance, and context precision.
- Role-based access control and document-level permissions.
- Improved document versioning and incremental indexing.
- Support for additional formats such as DOCX, TXT, and CSV.
- Enhanced monitoring, performance analytics, and deployment scalability.

---

## Project Status

**NEXORA is a developed and deployed RAG-based document intelligence application.**

The project includes document ingestion, semantic embeddings, vector storage, retrieval, context-aware generation, citation validation, fallback handling, evaluation, and an interactive Streamlit interface.

It demonstrates practical application of Python, RAG architecture, vector databases, embedding models, local LLM integration, software testing, and cloud deployment.

---

## Acknowledgements

Built using open-source tools and models from the Python, Streamlit, ChromaDB, FastEmbed, and Hugging Face ecosystems.

---

<p align = center>
  <b><i>NEXORA — Making document knowledge more intelligent, intuitive, and accessible.</b></i>
</p>
