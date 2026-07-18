"""Tests for core types and data structures."""
import pytest
from core.types import (
    TimeRange,
    Timestamp,
    EditSuggestion,
    EditSuggestionType,
    SpeechSegment,
    AudioAnalysis,
)


def test_time_range_duration() -> None:
    """Test TimeRange duration calculation."""
    tr = TimeRange(start=10.0, end=20.0)
    assert tr.duration == 10.0


def test_time_range_overlaps() -> None:
    """Test TimeRange overlap detection."""
    tr1 = TimeRange(start=0.0, end=10.0)
    tr2 = TimeRange(start=5.0, end=15.0)
    tr3 = TimeRange(start=20.0, end=30.0)
    
    assert tr1.overlaps(tr2) is True
    assert tr2.overlaps(tr1) is True
    assert tr1.overlaps(tr3) is False


def test_time_range_contains() -> None:
    """Test TimeRange contains check."""
    tr = TimeRange(start=10.0, end=20.0)
    
    assert tr.contains(15.0) is True
    assert tr.contains(10.0) is True
    assert tr.contains(20.0) is True
    assert tr.contains(5.0) is False
    assert tr.contains(25.0) is False


def test_timestamp_from_seconds() -> None:
    """Test Timestamp creation from seconds."""
    ts = Timestamp.from_seconds(3661.5)
    assert ts.hours == 1
    assert ts.minutes == 1
    assert ts.seconds == 1
    assert ts.milliseconds == 500


def test_timestamp_to_seconds() -> None:
    """Test Timestamp conversion to seconds."""
    ts = Timestamp(hours=1, minutes=1, seconds=1, milliseconds=500)
    assert ts.to_seconds() == 3661.5


def test_timestamp_string_format() -> None:
    """Test Timestamp string representation."""
    ts = Timestamp(hours=1, minutes=2, seconds=3, milliseconds=456)
    assert str(ts) == "01:02:03.456"


def test_edit_suggestion_creation() -> None:
    """Test EditSuggestion creation."""
    tr = TimeRange(start=0.0, end=10.0)
    suggestion = EditSuggestion(
        time_range=tr,
        suggestion_type=EditSuggestionType.REMOVE_SILENCE,
        description="Test suggestion",
        confidence=0.9,
        reasoning="Test reasoning",
        impact_level="high",
    )
    
    assert suggestion.time_range == tr
    assert suggestion.suggestion_type == EditSuggestionType.REMOVE_SILENCE
    assert suggestion.description == "Test suggestion"
    assert suggestion.confidence == 0.9


def test_speech_segment_creation() -> None:
    """Test SpeechSegment creation."""
    tr = TimeRange(start=0.0, end=5.0)
    segment = SpeechSegment(
        time_range=tr,
        text="Hello world",
        confidence=0.95,
        language="en",
    )
    
    assert segment.time_range == tr
    assert segment.text == "Hello world"
    assert segment.confidence == 0.95
    assert segment.language == "en"


def test_audio_analysis_creation() -> None:
    """Test AudioAnalysis creation."""
    tr = TimeRange(start=0.0, end=1.0)
    analysis = AudioAnalysis(
        time_range=tr,
        is_silent=False,
        is_ambient=True,
        sound_type="ambient",
        energy_level=0.5,
    )
    
    assert analysis.time_range == tr
    assert analysis.is_silent is False
    assert analysis.is_ambient is True
    assert analysis.sound_type == "ambient"