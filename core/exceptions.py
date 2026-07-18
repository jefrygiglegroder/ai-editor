"""Custom exceptions for AIEditor."""


class AIEditorException(Exception):
    """Base exception for AIEditor."""
    pass


class VideoProcessingError(AIEditorException):
    """Error during video processing."""
    pass


class AudioProcessingError(AIEditorException):
    """Error during audio processing."""
    pass


class ModelError(AIEditorException):
    """Error loading or running AI model."""
    pass


class SpeechRecognitionError(AIEditorException):
    """Error during speech recognition."""
    pass


class DatabaseError(AIEditorException):
    """Error accessing database."""
    pass


class ConfigurationError(AIEditorException):
    """Error in configuration."""
    pass


class FileNotFoundError(AIEditorException):
    """Required file not found."""
    pass


class InvalidVideoError(AIEditorException):
    """Invalid video file."""
    pass


class ProcessingTimeoutError(AIEditorException):
    """Processing took too long."""
    pass


class StorageError(AIEditorException):
    """Error accessing storage."""
    pass


class ExportError(AIEditorException):
    """Error exporting results."""
    pass