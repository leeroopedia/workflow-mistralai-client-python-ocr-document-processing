"""
OCR processing via the Mistral OCR API.

Wraps the ``client.ocr.process()`` call with configuration-driven defaults.
"""

import logging
from typing import Any, Dict, List, Optional

from mistralai import Mistral

logger = logging.getLogger(__name__)


def run_ocr(
    client: Mistral,
    document: Dict[str, Any],
    model: str = "mistral-ocr-latest",
    pages: Optional[List[int]] = None,
    include_image_base64: bool = True,
    image_limit: Optional[int] = None,
    image_min_size: Optional[int] = None,
    table_format: Optional[str] = None,
    extract_header: Optional[bool] = None,
    extract_footer: Optional[bool] = None,
) -> Any:
    """Run OCR on a document using the Mistral OCR API.

    Args:
        client: Authenticated Mistral client instance.
        document: Document descriptor dict (from ``prepare_document_from_url``
            or ``prepare_document_from_file``).
        model: OCR model identifier.
        pages: Specific 0-indexed page numbers to process. ``None`` processes
            all pages.
        include_image_base64: Whether to include base64-encoded images in the
            response.
        image_limit: Maximum number of images to extract.
        image_min_size: Minimum dimension (px) for extracted images.
        table_format: Table output format (e.g. ``"markdown"``).
        extract_header: Whether to extract document headers.
        extract_footer: Whether to extract document footers.

    Returns:
        ``OCRResponse`` object containing per-page results with markdown text,
        images, tables, and usage information.
    """
    doc_label = document.get("document_name") or document.get("file_id") or "document"
    logger.info("Starting OCR on '%s' with model '%s'", doc_label, model)

    kwargs: Dict[str, Any] = {
        "document": document,
        "model": model,
        "include_image_base64": include_image_base64,
    }

    if pages is not None:
        kwargs["pages"] = pages
    if image_limit is not None:
        kwargs["image_limit"] = image_limit
    if image_min_size is not None:
        kwargs["image_min_size"] = image_min_size
    if table_format is not None:
        kwargs["table_format"] = table_format
    if extract_header is not None:
        kwargs["extract_header"] = extract_header
    if extract_footer is not None:
        kwargs["extract_footer"] = extract_footer

    response = client.ocr.process(**kwargs)

    page_count = len(response.pages) if response.pages else 0
    logger.info("OCR complete: %d page(s) processed", page_count)

    return response
