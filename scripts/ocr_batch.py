#!/usr/bin/env python3
"""
Batch-process multiple documents via URL using the Mistral OCR API.

Reads document URLs from a text file (one URL per line) and processes each
sequentially, saving individual results to an output directory.

Usage:
    python scripts/ocr_batch.py --urls examples/sample_urls.txt --output-dir output/
    python scripts/ocr_batch.py --urls urls.txt --format markdown --output-dir results/
    python scripts/ocr_batch.py --help
"""

import argparse
import logging
import sys
from pathlib import Path

# Allow running from the repository root
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.client import create_client
from src.document import prepare_document_from_url
from src.ocr import run_ocr
from src.output import format_response, save_output
from src.output.formatter import print_summary

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)

EXTENSION_MAP = {
    "json": ".json",
    "markdown": ".md",
    "text": ".txt",
}


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--urls",
        required=True,
        help="Path to a text file with one document URL per line.",
    )
    parser.add_argument(
        "--output-dir",
        required=True,
        help="Directory to save OCR results.",
    )
    parser.add_argument(
        "--model",
        default="mistral-ocr-latest",
        help="OCR model identifier (default: mistral-ocr-latest).",
    )
    parser.add_argument(
        "--format",
        choices=["json", "markdown", "text"],
        default="json",
        help="Output format (default: json).",
    )
    parser.add_argument(
        "--no-images",
        action="store_true",
        help="Exclude base64 images from the response.",
    )
    parser.add_argument(
        "--api-key",
        default=None,
        help="Mistral API key (default: MISTRAL_API_KEY env var).",
    )
    args = parser.parse_args()

    urls_path = Path(args.urls)
    if not urls_path.is_file():
        logger.error("URLs file not found: %s", args.urls)
        sys.exit(1)

    urls = [
        line.strip()
        for line in urls_path.read_text().splitlines()
        if line.strip() and not line.strip().startswith("#")
    ]

    if not urls:
        logger.error("No URLs found in %s", args.urls)
        sys.exit(1)

    logger.info("Processing %d document(s)", len(urls))
    client = create_client(api_key=args.api_key)

    ext = EXTENSION_MAP[args.format]
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    succeeded = 0
    failed = 0

    for i, url in enumerate(urls, start=1):
        logger.info("[%d/%d] Processing: %s", i, len(urls), url)
        try:
            document = prepare_document_from_url(url=url)
            response = run_ocr(
                client=client,
                document=document,
                model=args.model,
                include_image_base64=not args.no_images,
            )
            print_summary(response)

            doc_name = url.rsplit("/", 1)[-1].split("?")[0] or f"document_{i}"
            doc_name = Path(doc_name).stem
            output_file = output_dir / f"{doc_name}{ext}"

            output = format_response(response, fmt=args.format)
            save_output(output, str(output_file))
            succeeded += 1
        except Exception:
            logger.exception("Failed to process: %s", url)
            failed += 1

    logger.info("Batch complete: %d succeeded, %d failed", succeeded, failed)


if __name__ == "__main__":
    main()
