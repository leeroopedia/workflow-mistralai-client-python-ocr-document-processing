#!/usr/bin/env python3
"""
Process a document via URL using the Mistral OCR API.

Usage:
    python scripts/ocr_from_url.py --url https://arxiv.org/pdf/2310.06825.pdf
    python scripts/ocr_from_url.py --url https://example.com/doc.pdf --format markdown
    python scripts/ocr_from_url.py --url https://example.com/doc.pdf --output results.json
    python scripts/ocr_from_url.py --help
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


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--url",
        required=True,
        help="Publicly accessible URL of the document (PDF or image).",
    )
    parser.add_argument(
        "--name",
        default=None,
        help="Human-readable document name (default: derived from URL).",
    )
    parser.add_argument(
        "--model",
        default="mistral-ocr-latest",
        help="OCR model identifier (default: mistral-ocr-latest).",
    )
    parser.add_argument(
        "--pages",
        default=None,
        help="Comma-separated 0-indexed page numbers to process (default: all).",
    )
    parser.add_argument(
        "--no-images",
        action="store_true",
        help="Exclude base64 images from the response.",
    )
    parser.add_argument(
        "--image-limit",
        type=int,
        default=None,
        help="Maximum number of images to extract.",
    )
    parser.add_argument(
        "--format",
        choices=["json", "markdown", "text"],
        default="json",
        help="Output format (default: json).",
    )
    parser.add_argument(
        "--output",
        default=None,
        help="Save output to this file path instead of printing to stdout.",
    )
    parser.add_argument(
        "--api-key",
        default=None,
        help="Mistral API key (default: MISTRAL_API_KEY env var).",
    )
    args = parser.parse_args()

    # Parse pages
    pages = None
    if args.pages:
        pages = [int(p.strip()) for p in args.pages.split(",")]

    # Step 1 & 2: Initialize client
    client = create_client(api_key=args.api_key)

    # Step 3: Prepare document
    document = prepare_document_from_url(url=args.url, document_name=args.name)

    # Step 4: Run OCR
    response = run_ocr(
        client=client,
        document=document,
        model=args.model,
        pages=pages,
        include_image_base64=not args.no_images,
        image_limit=args.image_limit,
    )

    # Step 5: Process results
    print_summary(response)
    output = format_response(response, fmt=args.format)

    if args.output:
        save_output(output, args.output)
    else:
        print(output)

    logger.info("Done.")


if __name__ == "__main__":
    main()
