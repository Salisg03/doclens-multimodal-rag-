# Multimodal Document RAG (`multimodal-doc-rag`)

A modular, layered **Retrieval-Augmented Generation (RAG)** application for accurate question answering over PDF documents with page-level source citations, guardrails, and step-by-step latency profiling.

Designed following **Layered / Clean Architecture** principles, the codebase currently runs a complete **V1 Text-RAG** pipeline (`PyMuPDF` + `multilingual-e5-small` + `FAISS` + `Groq LLM` + `Streamlit`) and is structured to plug in a **V2 Vision-Language Model (VLM)** branch to compare text extraction against visual page understanding on tables, charts, and complex layouts.

---

## Architecture Overview

The application is decoupled into four distinct layers with strict separation of concerns and dependency injection:

```text
Presentation (Streamlit UI)
       │
       ▼
Application (RAGPipeline Orchestrator)
       ├──► Domain (Schemas & Guardrails)
       └──► Infrastructure (PDFIngestor, FAISSVectorStore, LLMClient)
```

---

## Repository Structure

```text
multimodal-doc-rag/
├── application/
│   ├── __init__.py
│   └── rag_pipeline.py
├── domain/
│   ├── __init__.py
│   ├── guardrails.py
│   └── schemas.py
├── infrastructure/
│   ├── __init__.py
│   ├── llm_client.py
│   ├── pdf_ingestor.py
│   └── vector_store.py
├── presentation/
│   ├── __init__.py
│   └── app_streamlit.py
├── tests/
│   ├── create_demo_pdf.py
│   └── eval_v1.py
├── data/
│   ├── .gitkeep
│   ├── demo_rapport.pdf
│   └── results_v1.json
├── requirements.txt
└── README.md
```

### Detailed Module Breakdown

#### `domain/` — Core Data Models & Business Rules
* **`domain/__init__.py`**: Marks `domain` as a Python package.
* **`domain/schemas.py`**: Defines immutable and typed data contracts shared across all layers:
  * `DocumentChunk` (`chunk_id`, `page_num`, `text`)
  * `RetrievalResult` (`chunk`, `score`)
  * `RAGResponse` (`answer`, `sources`, `timings_ms`, `status`)
* **`domain/guardrails.py`**: Enforces input and output safety policies:
  * Input validation: `.pdf` extension check, `%PDF` magic-byte header verification, 20 MB file size cap, and 500-character question limit.
  * Output post-processing: detects abstention (`"not_found"`), empty responses, and ensures safe fallback messages when information is absent from the document.

#### `application/` — Workflow Orchestration
* **`application/__init__.py`**: Marks `application` as a Python package.
* **`application/rag_pipeline.py`**: Contains `RAGPipeline`, the central orchestrator coordinating input guardrails, SHA-256 file-hash caching (avoiding redundant re-indexing on repeated queries for the same PDF), PDF chunking, FAISS semantic retrieval, prompt construction (with XML `<contexte>` isolation against prompt injection), LLM inference, output post-processing, and millisecond-level latency profiling (`indexation`, `recherche`, `generation`, `total`). Uses dependency injection so components (such as adding a VLM reader) can be swapped seamlessly.

#### `infrastructure/` — Technical Adapters & External Services
* **`infrastructure/__init__.py`**: Marks `infrastructure` as a Python package.
* **`infrastructure/pdf_ingestor.py`**: Implements `PDFIngestor` using `PyMuPDF` (`fitz`) to extract text page by page and split it into overlapping chunks (`chunk_size=800`, `overlap=150`) while preserving source page numbers.
* **`infrastructure/vector_store.py`**: Implements `FAISSVectorStore` using `intfloat/multilingual-e5-small` (384-dimensional dense embeddings) and `FAISS` (`IndexFlatIP` on L2-normalized vectors for exact cosine similarity). Applies E5 asymmetric prefixes (`"passage: "` during indexing, `"query: "` during retrieval).
* **`infrastructure/llm_client.py`**: Implements `LLMClient`, a lightweight wrapper around the Groq Python SDK (defaulting to `openai/gpt-oss-20b`, overridable via the `GROQ_MODEL` environment variable) with configurable timeouts and low-temperature generation for factual grounding.

#### `presentation/` — User Interface
* **`presentation/__init__.py`**: Marks `presentation` as a Python package.
* **`presentation/app_streamlit.py`**: Implements the interactive Streamlit web application. Uses `@st.cache_resource` to load the embedding model once globally and `st.session_state` to isolate per-user `RAGPipeline` instances. Displays the generated answer, cited source pages, expandable retrieved chunks with cosine similarity scores, and step-by-step execution timings.

#### `tests/` — Test Data Generation & Automated Evaluation
* **`tests/create_demo_pdf.py`**: Generates a 4-page synthetic PDF (`data/demo_rapport.pdf`) containing narrative text, structured financial tables, technical specifications, and forward-looking statements.
* **`tests/eval_v1.py`**: Automated evaluation runner executing a 10-question benchmark (`CASES`) covering factual extraction, tabular lookup, and out-of-scope abstention tests. Outputs per-question accuracy, page retrieval verification, and latency metrics to `data/results_v1.json`.

#### `data/` — Artifacts & Benchmark Outputs
* **`data/.gitkeep`**: Keeps the `data/` directory tracked in Git.
* **`data/demo_rapport.pdf`**: Sample 4-page PDF generated for reproducible V1 testing.
* **`data/results_v1.json`**: Structured JSON log of the V1 benchmark run (answers, status codes, correctness flags, page hits, and latency breakdown).

#### Root Files
* **`requirements.txt`**: Pinned Python dependencies (`streamlit`, `PyMuPDF`, `faiss-cpu`, `sentence-transformers`, `groq`, `numpy`).

---

## Tech Stack

* **Language:** Python 3.10+
* **UI:** Streamlit
* **PDF Parsing:** PyMuPDF (`fitz`)
* **Embeddings:** `intfloat/multilingual-e5-small` (`sentence-transformers`)
* **Vector Index:** FAISS (`faiss-cpu`, `IndexFlatIP`)
* **LLM Inference:** Groq API (`openai/gpt-oss-20b` / `llama-3.1-8b-instant`)

---

## Quickstart

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure your Groq API key
Create a free API key at [console.groq.com](https://console.groq.com/) and export it:

**Linux / macOS:**
```bash
export GROQ_API_KEY="gsk_your_api_key_here"
```

**Windows (PowerShell):**
```powershell
$env:GROQ_API_KEY="gsk_your_api_key_here"
```

*(Optional)* Override the default model:
```bash
export GROQ_MODEL="llama-3.1-8b-instant"
```

### 3. Run the evaluation benchmark
```bash
python tests/create_demo_pdf.py
python tests/eval_v1.py
```

### 4. Launch the Streamlit app
```bash
streamlit run presentation/app_streamlit.py
```

---

## Development Roadmap

### Completed (V1 — Text Modality)
- [x] Designed modular Layered / Clean Architecture (`domain`, `application`, `infrastructure`, `presentation`).
- [x] Built PDF text extraction and overlapping chunking pipeline with page metadata (`PyMuPDF`).
- [x] Implemented semantic vector indexing and search (`multilingual-e5-small` + `FAISS IndexFlatIP`).
- [x] Integrated Groq LLM inference with strict page-citation prompting and prompt-injection isolation.
- [x] Added input/output guardrails (`%PDF` magic-byte check, file size & query length limits, abstention detection).
- [x] Built interactive Streamlit interface with global model caching, per-session pipeline state, and latency profiling.
- [x] Created a 10-case automated evaluation suite (`eval_v1.py`) saving structured metrics to JSON.

### Planned (V2 — Multimodal & Production Enhancements)
- [ ] **Vision Modality (VLM Pipeline):** Render PDF pages to images and add an `infrastructure/vlm_client.py` adapter to query pages visually (for complex tables, charts, diagrams, and scanned PDFs).
- [ ] **Text vs. Vision Comparison Engine:** Extend `tests/` to benchmark V1 (Text-RAG) vs. V2 (Vision-RAG) across real-world multi-page documents containing visual tables and figures (accuracy, citation precision, and latency/cost trade-offs).
- [ ] **Extended Guardrails:** Add similarity-score thresholding for low-confidence retrieval rejection and automated handling/warning for scanned image-only PDFs in V1 mode.
- [ ] **UI Mode Switcher:** Add a toggle (and side-by-side comparison view) in `app_streamlit.py` to switch between Text-RAG, Vision-RAG, or Hybrid mode.
- [ ] **Adaptive Routing Agent (Bonus):** Implement an orchestration agent that inspects query/page complexity and dynamically routes between fast Text-RAG and Vision-RAG.
- [ ] **Deployment:** Containerize and deploy the live demo on Hugging Face Spaces with environment-based secret management.