class ReadmeForgeError(Exception):
    """Base exception for all readme-forge errors."""


class ScannerError(ReadmeForgeError):
    """Raised when repository scanning fails."""


class AnalyzerError(ReadmeForgeError):
    """Raised when repository analysis fails."""


class ProviderError(ReadmeForgeError):
    """Raised when an LLM provider fails."""


class ProviderNotAvailableError(ProviderError):
    """Raised when the requested provider is not available (missing SDK or key)."""


class ConfigurationError(ReadmeForgeError):
    """Raised when configuration is invalid or missing."""


class WriterError(ReadmeForgeError):
    """Raised when writing output fails."""


class RepositoryNotFoundError(ScannerError):
    """Raised when the repository path does not exist."""
