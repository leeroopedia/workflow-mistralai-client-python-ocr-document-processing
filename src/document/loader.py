"""
Document input preparation for the Mistral OCR API.

Supports two modes:
  - URL-based: provide a publicly accessible document URL
  - File-based: upload a local file via the Mistral Files API
"""

import logging
import urllib.request
from pathlib import Path
from typing import Any, Dict, Optional

from mistralai import Mistral

logger = logging.getLogger(__name__)


def prepare_document_from_url(
    url: str,
    document_name: Optional[str] = None,
) -> Dict[str, Any]:
    """Build a document descriptor for a URL-based document.

    Args:
        url: Publicly accessible URL of the document (PDF or image).
        document_name: Human-readable name for the document. Defaults to
            the last segment of the URL path.

    Returns:
        Dictionary suitable for the ``document`` parameter of ``ocr.process()``.
    """
    if document_name is None:
        document_name = url.rsplit("/", 1)[-1].split("?")[0] or "document"

    logger.info("Prepared URL document: %s (%s)", document_name, url)
    return {
        "type": "document_url",
        "document_url": url,
        "document_name": document_name,
    }


def prepare_document_from_file(
    client: Mistral,
    file_path: str,
) -> Dict[str, Any]:
    """Upload a local file and build a document descriptor.

    The file is uploaded to the Mistral Files API with purpose ``"ocr"``,
    and the returned file ID is used to construct the document descriptor.

    Args:
        client: Authenticated Mistral client instance.
        file_path: Path to a local PDF or image file.

    Returns:
        Dictionary suitable for the ``document`` parameter of ``ocr.process()``.

    Raises:
        FileNotFoundError: If the file does not exist.
    """
    path = Path(file_path)
    if not path.is_file():
        raise FileNotFoundError(f"Document not found: {file_path}")

    logger.info("Uploading file: %s", path.name)
    uploaded = client.files.upload(
        file={
            "file_name": path.stem,
            "content": path.read_bytes(),
        },
        purpose="ocr",
    )
    logger.info("File uploaded with ID: %s", uploaded.id)

    return {
        "type": "file",
        "file_id": uploaded.id,
    }


def download_file(url: str, dest: str) -> Path:
    """Download a file from a URL to a local path.

    Args:
        url: URL to download from.
        dest: Local destination file path.

    Returns:
        Path object for the downloaded file.
    """
    dest_path = Path(dest)
    if not dest_path.exists():
        logger.info("Downloading %s -> %s", url, dest)
        urllib.request.urlretrieve(url, str(dest_path))
    else:
        logger.info("File already exists: %s", dest)
    return dest_path
