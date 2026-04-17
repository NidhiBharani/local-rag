# Architecture

## Scope

This document describes two different views of the repository:

- the architecture that is actually present in the current codebase
- the architecture that the repository structure appears to be preparing for

That distinction matters because the current branch provides storage and datasets, but not the application layer normally associated with RAG systems.

## Implemented Architecture

At the moment, the repository is a static asset bundle with one infrastructure component.

```mermaid
flowchart TD
    U["Developer"] --> R["Repository checkout"]
    R --> C["code/<br/>empty placeholder"]
    R --> D1["data/oncology/<br/>pre-chunked text records"]
    R --> D2["data/WW2_alternate_history/<br/>PDF source docs"]
    R --> Q["data/questions.txt"]
    R --> V["qdrant-db/docker-compose.yaml"]
    V --> DB["Qdrant container"]

    D1 -. no ingestion code .-> DB
    D2 -. no ingestion code .-> DB
    Q -. no evaluator .-> DB
```
### Implemented components

| Component | Present | Notes |
| --- | --- | --- |
| Document corpus | Yes | Two separate domains: oncology text chunks and WW2 PDFs |
| Question set | Yes | 5 questions in plain text |
| Vector DB definition | Yes | Docker Compose for Qdrant |
| Ingestion pipeline | No | No scripts or modules checked in |
| Embedding generation | No | No model configuration or runtime |
| Retrieval API / CLI | No | No entrypoint in `code/` |
| Evaluation harness | No | No linkage from questions to corpus |
| Tests | No | No test files or test config |

## Data Flow In The Current Branch

The current branch has no executable end-to-end data flow. The only real runtime flow is:

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Compose as Docker Compose
    participant Qdrant as Qdrant

    Dev->>Compose: docker compose up -d
    Compose->>Qdrant: Start container
    Qdrant-->>Dev: Expose ports 6333 / 6334
    Note over Dev,Qdrant: No repo code populates collections or issues queries
```

## Inferred Target Architecture

Based on the repository name, the dataset shapes, and the inclusion of Qdrant, the intended application likely follows a standard local RAG design.

```mermaid
flowchart TD
    A["Raw documents"] --> B["Loaders"]
    B --> C["Normalization"]
    C --> D["Chunking"]
    D --> E["Embedding model"]
    E --> F["Qdrant collection"]

    G["User query"] --> H["Query embedding"]
    H --> F
    F --> I["Similarity search"]
    I --> J["Retrieved context"]
    J --> K["Prompt builder"]
    K --> L["LLM"]
    L --> M["Answer + citations"]
```

## Recommended Logical Modules

If implementation starts from the current scaffold, the codebase will likely benefit from these modules:

| Module | Responsibility |
| --- | --- |
| `loaders` | Read PDF and text inputs into a normalized internal document type |
| `preprocessing` | Clean text, attach metadata, and define chunking rules |
| `embeddings` | Generate document and query embeddings |
| `vector_store` | Manage Qdrant collections and payload schemas |
| `retrieval` | Run similarity search and reranking |
| `generation` | Build prompts and call an LLM |
| `evaluation` | Execute `questions.txt` against a selected corpus |
| `config` | Centralize model, collection, and storage settings |

## Architectural Ambiguities To Resolve

Before adding code, these decisions need to be made explicitly:

### 1. Corpus ownership

The repo contains two unrelated corpora:

- oncology research chunks
- WW2 alternate-history PDFs

A RAG application should usually target one domain per collection and one evaluation set per domain. The repo currently does not define whether:

- one of these datasets is experimental and the other is canonical
- both datasets should share one collection
- separate collections should be created per domain

### 2. Source of truth

The oncology documents are already chunked and serialized into a text representation containing metadata. That raises a design question:

- should ingestion treat these files as final chunk records
- or should the system go back to original source papers and recompute chunking

### 3. Retrieval target

`questions.txt` appears WW2-focused, so an oncology-only retrieval system would not answer that evaluation set correctly.

## Suggested Collection Strategy

If both domains stay in the repository, separate collections are the safer design:

```mermaid
flowchart LR
    A["Oncology corpus"] --> B["oncology collection"]
    C["WW2 corpus"] --> D["ww2 collection"]
    E["Question router or explicit selection"] --> B
    E --> D
```

This avoids cross-domain retrieval contamination and keeps evaluation interpretable.

## Operational Notes

- `qdrant-db/docker-compose.yaml` names the service `qdrand-db` while the container name is `qdrant-db`.
- The Compose file defines storage persistence through the `qdrant_storage` volume.
- No collection schema, payload schema, or snapshot strategy is defined yet.

## Summary

Today, this repository is best understood as:

- a local vector database bootstrap
- a preloaded document inventory
- a placeholder for future RAG code

It is not yet a runnable local RAG application.
