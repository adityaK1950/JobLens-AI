"""Custom exceptions for DocMind AI."""


class LoaderError(Exception):
    """Raised when the Loader fails to extract text from a file."""


class LLMTimeoutError(Exception):
    """Raised when an LLM API call exceeds the configured timeout."""


class LLMProviderError(Exception):
    """Raised when an LLM provider call fails."""


class LLMExhaustedError(Exception):
    """Raised when all LLM retries are exhausted."""
