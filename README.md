# Mistral OCR Document Processing

> Extract text, tables, and images from PDFs and document images using the Mistral AI OCR API.

## Overview

### What is this?

A ready-to-use workflow for converting documents into structured, machine-readable content. Point it at a PDF or image — either a URL or a local file — and get back the extracted text (as markdown), tables, and images, organized page by page.

### Why use this?

Manually extracting content from scanned PDFs, invoices, academic papers, or form images is tedious and error-prone. This workflow wraps the Mistral OCR API into a clean pipeline so you can go from raw document to structured output with a single command.

### When to use this?

Use this workflow when you need to:
- Digitize scanned or image-based PDFs into searchable text
- Extract tables from financial reports, invoices, or forms
- Pull images and figures from academic papers or technical documents
- Build document-understanding pipelines that feed into downstream processing

**Example use cases:**
- Convert a batch of archived PDF invoices into structured JSON for an accounting system
- Extract figures and text from arXiv papers for a research knowledge base
- Digitize scanned contracts to make them searchable and indexable

---

## Quick Start

### Prerequisites

- Python 3.10+
- A [Mistral AI API key](https://console.mistral.ai/)

### Installation

```bash
git clone https://github.com/leeroopedia/workflow-mistralai-client-python-ocr-document-processing.git
cd workflow-mistralai-client-python-ocr-document-processing
pip install -r requirements.txt
```

### Set your API key

```bash
export MISTRAL_API_KEY="your-api-key-here"
```

### Basic Usage

```bash
# OCR a PDF from a URL
python scripts/ocr_from_url.py --url https://arxiv.org/pdf/2310.06825.pdf

# OCR a local file
python scripts/ocr_from_file.py --file document.pdf

# Get markdown output instead of JSON
python scripts/ocr_from_url.py --url https://arxiv.org/pdf/2310.06825.pdf --format markdown

# Save results to a file
python scripts/ocr_from_url.py --url https://arxiv.org/pdf/2310.06825.pdf --output results.json
```

---

## Project Structure

```
workflow-mistralai-client-python-ocr-document-processing/
├── README.md
├── requirements.txt
├── .gitignore
├── config/
│   └── default.yaml              # Default OCR parameters
├── src/
│   ├── __init__.py
│   ├── client/
│   │   ├── __init__.py
│   │   └── mistral_client.py     # Client initialization & auth
│   ├── document/
│   │   ├── __init__.py
│   │   └── loader.py             # Document input (URL or file upload)
│   ├── ocr/
│   │   ├── __init__.py
│   │   └── processor.py          # OCR API invocation
│   └── output/
│       ├── __init__.py
│       └── formatter.py          # Result formatting & export
├── scripts/
│   ├── ocr_from_url.py           # Entry point: process document by URL
│   ├── ocr_from_file.py          # Entry point: process local file
│   └── ocr_batch.py              # Entry point: batch-process multiple URLs
└── examples/
    └── sample_urls.txt           # Example URLs for batch processing
```

**Why this structure?** The workflow follows a document-processing pipeline pattern: **prepare input** → **call API** → **format output**. Each stage is isolated in its own module under `src/`, making it straightforward to swap components (e.g., adding a new output format) without touching unrelated code. The `scripts/` directory provides thin CLI entry points that compose these modules together.

---

## Configuration

### Key Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--model` | OCR model identifier | `mistral-ocr-latest` |
| `--format` | Output format: `json`, `markdown`, `text` | `json` |
| `--pages` | Comma-separated 0-indexed page numbers | all pages |
| `--no-images` | Exclude base64 images from response | `false` |
| `--image-limit` | Max images to extract | no limit |
| `--output` | File path to save results | stdout |
| `--api-key` | Mistral API key (overrides env var) | `MISTRAL_API_KEY` |

The `config/default.yaml` file provides default values for programmatic use. CLI flags always take precedence.

---

## Detailed Usage

### OCR from URL

Process a publicly accessible document by URL:

```bash
python scripts/ocr_from_url.py \
    --url https://arxiv.org/pdf/2310.06825.pdf \
    --name "mistral-7b-paper" \
    --format json \
    --output output/mistral_7b.json
```

### OCR from Local File

Upload and process a local PDF or image:

```bash
python scripts/ocr_from_file.py \
    --file path/to/document.pdf \
    --format markdown \
    --output output/document.md
```

The file is uploaded to Mistral's Files API with purpose `"ocr"`, then processed.

### Batch Processing

Process multiple documents from a URL list:

```bash
python scripts/ocr_batch.py \
    --urls examples/sample_urls.txt \
    --output-dir output/ \
    --format json
```

The URL file should contain one URL per line. Lines starting with `#` are treated as comments.

### Processing Specific Pages

Extract only certain pages (0-indexed):

```bash
python scripts/ocr_from_url.py \
    --url https://example.com/report.pdf \
    --pages 0,1,5
```

### Output Formats

- **json** — Full structured response including pages, images, tables, and usage info
- **markdown** — Extracted text per page in markdown, with image counts
- **text** — Plain text per page, separated by page markers

---

## Workflow Steps

This workflow executes 5 steps:

1. **Install SDK & Configure Auth** — `pip install mistralai` and set `MISTRAL_API_KEY`
2. **Initialize Mistral Client** — Create an authenticated `Mistral` instance
3. **Prepare Document Input** — Build a document descriptor from a URL or uploaded file
4. **Call OCR API** — Invoke `client.ocr.process()` with the document and model
5. **Process OCR Results** — Parse pages, extract markdown/images/tables, format output

---

## References

- [Mistral AI Python Client](https://github.com/mistralai/client-python) — Source SDK
- [Mistral AI Documentation](https://docs.mistral.ai) — Official API docs
- [Mistral OCR API](https://docs.mistral.ai/capabilities/document/) — OCR-specific documentation

---

## License

This project is provided as a workflow reference implementation. See the [Mistral AI Python Client license](https://github.com/mistralai/client-python/blob/main/LICENSE) for SDK terms.
