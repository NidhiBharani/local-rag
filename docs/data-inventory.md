# Data Inventory

## Overview

The repository contains two corpora and one question file.

```mermaid
flowchart TD
    A["data/"] --> B["oncology/<br/>632 text records"]
    A --> C["WW2_alternate_history/<br/>3 PDFs"]
    A --> D["questions.txt<br/>5 questions"]

    D --> E["Likely paired by topic with WW2 corpus"]
    B --> F["Different domain: oncology research"]
```
## Dataset Summary

| Path | Files | Approx. Size | Format | Role |
| --- | --- | --- | --- | --- |
| `data/oncology/` | 632 | 2.5 MB | UTF-8 text | Pre-chunked research corpus |
| `data/WW2_alternate_history/` | 3 | 92 KB | PDF | Alternate-history source docs |
| `data/questions.txt` | 1 | negligible | Plain text | Prompt / evaluation seed |

## Oncology Corpus

### Shape

Each file under `data/oncology/` is a single UTF-8 text record with no line terminator. The stored format looks like a serialized document object:

```text
page_content='...chunk text...' metadata={'Published': '...', 'Title': '...', ...}
```

This suggests the corpus was produced by an upstream preprocessing step and then exported as chunk-level records instead of raw articles.

### Metadata fields

Every oncology record includes the same metadata keys:

- `Published`
- `Title`
- `Authors`
- `Summary`
- `entry_id`
- `published_first_time`
- `comment`
- `journal_ref`
- `doi`
- `primary_category`
- `categories`
- `links`
- `start_index`

### Unique source papers

Although there are 632 files, they map to only 5 unique source papers.

| Chunk Count | Paper Title |
| --- | --- |
| 206 | Artificial General Intelligence for Radiation Oncology |
| 152 | A configurable computer simulation model for reducing patient waiting time in oncology departments |
| 114 | DROID: Dose-ranging Approach to Optimizing Dose in Oncology Drug Development |
| 83 | A Survey on Recent Advancements for AI Enabled Radiomics in Neuro-Oncology |
| 77 | Extracting Concepts for Precision Oncology from the Biomedical Literature |

### Chunking behavior

The `start_index` metadata field ranges from `0` up to `94331`, which indicates each paper was split into multiple ordered chunks. Example progression for one title:

```mermaid
flowchart LR
    A["Paper"] --> B["Chunk start_index=0"]
    B --> C["Chunk start_index=453"]
    C --> D["Chunk start_index=935"]
    D --> E["..."]
```

This supports the interpretation that the oncology directory is already an ingestion output, not a raw-input directory.

### Implications for implementation

- You can ingest these files directly into a vector store if you trust the existing chunking.
- You should not assume one file equals one paper.
- If provenance matters, the original unchunked source documents are not present in this repository.

## WW2 Alternate History Corpus

`data/WW2_alternate_history/` contains:

- `story1.pdf`
- `story2.pdf`
- `story3.pdf`

These are the only PDF documents in the repository. Their filenames and the topic of `questions.txt` strongly suggest they are the intended retrieval source for the WW2 questions. That is an inference from repository structure and question content, not an explicit contract stored in code.

## Question File

`data/questions.txt` contains 5 questions:

1. Were there airplanes in the Edo period, Japan?
2. When was the World War 2 fought.
3. What was the main weapon used in the World War 2 conflict?
4. What was France's involvement in World War 2?
5. What did the british do to undermine Japanese Industrial complex?

### Observations

- The questions are historical and WW2-oriented.
- They do not match the oncology corpus domain.
- The file is plain text rather than JSON, CSV, or a structured evaluation schema.
- Numbering is inconsistent: the first three lines are prefixed, the last two are not.

## Domain Relationship

The datasets currently sit side by side without any checked-in routing or mapping logic.

```mermaid
flowchart LR
    A["questions.txt"] -->|topic match| B["WW2 PDFs"]
    A -. topic mismatch .-> C["Oncology chunks"]
```

## Data Caveats

### 1. Mixed domains

This repo combines medical research content with WW2 alternate-history content. Without collection separation, retrieval quality will be noisy.

### 2. Serialized text format

The oncology files are text representations of document objects rather than canonical JSON or raw text. Any loader will need to parse or normalize that format.

### 3. Missing provenance pipeline

The repository does not include scripts showing:

- how the oncology articles were fetched
- how chunk sizes were chosen
- how metadata was attached
- whether overlap was used

### 4. Evaluation ambiguity

There is no explicit statement of which corpus should be queried by `questions.txt`.

## Suggested Documentation Contract For Future Code

When code is added, the project should document:

- which directories are raw inputs
- which directories are preprocessed outputs
- which collection each dataset maps to
- which question sets evaluate which corpus
- which metadata fields are required for retrieval and citations
