# Local RAG

`local-rag` is currently a repository scaffold for a local retrieval-augmented generation setup rather than a complete runnable application. The checked-in assets are:

- a local vector database definition for Qdrant
- a prepared oncology text corpus
- a small alternate-history World War II PDF corpus
- a question file that appears intended for retrieval or QA evaluation
- an empty `code/` directory reserved for future application logic

There is no ingestion pipeline, embedding code, retrieval service, CLI, API, dependency manifest, or test suite in the current `main` branch.

## Current State

```mermaid
flowchart TD
    A["Repository: local-rag"] --> B["code/<br/>placeholder only"]
    A --> C["data/oncology/<br/>632 UTF-8 text chunks"]
    A --> D["data/WW2_alternate_history/<br/>3 PDF files"]
    A --> E["data/questions.txt<br/>5 questions"]
    A --> F["qdrant-db/docker-compose.yaml<br/>Qdrant container definition"]

    B --> B1["No source files checked in"]
    F --> F1["Provides vector DB runtime only"]
    C --> C1["Chunked article text + metadata"]
    D --> D1["Likely source material for WW2 questions"]
```
## Repository Layout

```text
.
├── code/
├── data/
│   ├── WW2_alternate_history/
│   │   ├── story1.pdf
│   │   ├── story2.pdf
│   │   └── story3.pdf
│   ├── oncology/
│   │   ├── document_1.txt
│   │   ├── ...
│   │   └── document_632.txt
│   └── questions.txt
└── qdrant-db/
    └── docker-compose.yaml
```

## What Is Implemented

### 1. Data assets

The repository contains two corpora:

- `data/oncology/`: 632 UTF-8 `.txt` files, each stored as a single long line. These are not raw papers; they are chunk-like records containing `page_content='...' metadata={...}`.
- `data/WW2_alternate_history/`: 3 PDF files named `story1.pdf`, `story2.pdf`, and `story3.pdf`.

The oncology corpus is already pre-segmented. Across the 632 chunk files, the metadata resolves to 5 unique paper titles:

| Chunks | Title |
| --- | --- |
| 206 | Artificial General Intelligence for Radiation Oncology |
| 152 | A configurable computer simulation model for reducing patient waiting time in oncology departments |
| 114 | DROID: Dose-ranging Approach to Optimizing Dose in Oncology Drug Development |
| 83 | A Survey on Recent Advancements for AI Enabled Radiomics in Neuro-Oncology |
| 77 | Extracting Concepts for Precision Oncology from the Biomedical Literature |

### 2. Question set

`data/questions.txt` contains 5 questions. By topic, they appear aligned with the World War II PDF corpus rather than the oncology corpus. That means the repository currently mixes at least two unrelated domains:

- oncology article chunks
- World War II alternate-history PDFs and WW2 questions

This is important when building retrieval or evaluation code later, because the repo does not currently define which corpus should answer which question set.

### 3. Vector database infrastructure

`qdrant-db/docker-compose.yaml` provisions a Qdrant container and exposes the standard ports:

- `6333` for the HTTP API
- `6334` for the gRPC API

Persistent storage is backed by the named Docker volume `qdrant_storage`.

## Intended Architecture

The repository name and layout strongly suggest the target system is a local RAG pipeline. That pipeline is not implemented yet, but the likely intended shape is:

```mermaid
flowchart LR
    A["Source documents<br/>TXT / PDF"] --> B["Loader"]
    B --> C["Chunking"]
    C --> D["Embedding model"]
    D --> E["Qdrant collection"]
    F["User question"] --> G["Embed query"]
    G --> E
    E --> H["Top-k retrieval"]
    H --> I["Prompt assembly"]
    I --> J["LLM answer"]
```

See [docs/architecture.md](docs/architecture.md) for a deeper breakdown and [docs/data-inventory.md](docs/data-inventory.md) for dataset-level details.

## Running Qdrant

From the repository root:

```bash
cd qdrant-db
docker compose up -d
```

After startup, Qdrant should be reachable on:

- `http://localhost:6333`
- `localhost:6334`

This only starts the vector database. It does not ingest documents or create collections automatically.

## Gaps To Fill Before This Becomes A Working RAG App

The following pieces are missing from the repository:

- document loaders for the PDF and text corpora
- a chunking strategy definition for new documents
- embedding model selection and embedding generation code
- Qdrant collection creation and upsert logic
- a retrieval layer for semantic search
- an answer-generation layer that uses retrieved context
- evaluation scripts tying `questions.txt` to a chosen corpus
- dependency and environment setup files
- tests and developer tooling

## Recommended Next Build Order

1. Decide which corpus is the active target for the first RAG implementation.
2. Add a dependency manifest and a reproducible local environment.
3. Implement a document ingestion script that normalizes source records.
4. Add embedding and Qdrant upsert code.
5. Add a query path and evaluation harness for `questions.txt`.

## Documentation Map

- [docs/architecture.md](docs/architecture.md): current-state and target-state architecture
- [docs/data-inventory.md](docs/data-inventory.md): corpus structure, counts, and caveats
