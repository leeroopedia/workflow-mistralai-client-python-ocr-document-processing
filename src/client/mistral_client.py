"""
Mistral client factory.

Handles initialization of the Mistral SDK client with API key authentication.
"""

import logging
import os
from typing import Optional

from mistralai import Mistral

logger = logging.getLogger(__name__)


def create_client(api_key: Optional[str] = None) -> Mistral:
    """Create and return a configured Mistral client.

    Args:
        api_key: Mistral API key. If not provided, reads from the
            MISTRAL_API_KEY environment variable.

    Returns:
        Configured Mistral client instance.

    Raises:
        ValueError: If no API key is provided or found in the environment.
    """
    key = api_key or os.environ.get("MISTRAL_API_KEY")
    if not key:
        raise ValueError(
            "Mistral API key is required. Set the MISTRAL_API_KEY environment "
            "variable or pass api_key explicitly."
        )

    logger.info("Initializing Mistral client")
    client = Mistral(api_key=key)
    return client
